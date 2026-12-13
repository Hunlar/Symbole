from __future__ import annotations
import ast, importlib.util, inspect, logging, re, sys
from pathlib import Path
from urllib.parse import urlparse
import aiohttp
from userbot.compat import activate as activate_legacy, deactivate as deactivate_legacy

log = logging.getLogger("bozkurt.plugins")
NAME = re.compile(r"^[a-zA-Z0-9_-]{1,48}$")
ALLOWED_HOSTS = {"raw.githubusercontent.com", "gist.githubusercontent.com"}

class PluginLoader:
    """Telethon plugin loader supporting setup/register/plugin entrypoints."""
    def __init__(self, client, registry, folder):
        self.client, self.registry, self.folder = client, registry, Path(folder)
        self.modules = {}
        self.folder.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _validate_name(name):
        if not NAME.fullmatch(name):
            raise ValueError("Geçersiz eklenti adı.")

    @staticmethod
    def validate_source(source, filename="<plugin>"):
        tree = ast.parse(source, filename=filename)
        # Ultroid-style plugins register handlers through decorators at import time.
        # Keep syntax validation here; load() verifies that handlers or an entrypoint exist.
        return tree

    async def load_all(self):
        for path in sorted(self.folder.glob("*.py")):
            if path.name.startswith("_"):
                continue
            try:
                self.load(path.stem)
            except Exception:
                log.exception("Eklenti yüklenemedi: %s", path.name)

    def _call_entry(self, fn):
        if inspect.iscoroutinefunction(fn):
            raise TypeError("Asenkron eklenti girişleri desteklenmiyor.")
        params = [p for p in inspect.signature(fn).parameters.values()
                  if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)]
        if any(p.kind == p.VAR_POSITIONAL for p in inspect.signature(fn).parameters.values()) or len(params) >= 2:
            fn(self.client, self.registry)
        elif len(params) == 1:
            fn(self.client)
        else:
            raise TypeError("Eklenti giriş fonksiyonu client parametresi almalı.")

    def load(self, name):
        self._validate_name(name)
        if name in self.modules:
            raise RuntimeError("Eklenti zaten yüklü; önce .unload kullan.")
        path = self.folder / f"{name}.py"
        if not path.is_file():
            raise FileNotFoundError(path)
        source = path.read_text(encoding="utf-8")
        self.validate_source(source, str(path))
        module_name = f"bozkurt_ext_{name}"
        spec = importlib.util.spec_from_file_location(module_name, path)
        if spec is None or spec.loader is None:
            raise ImportError("Python eklenti yükleyicisi oluşturulamadı.")
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        token = activate_legacy(self.client, self.registry, name)
        try:
            spec.loader.exec_module(module)
            module.__bozkurt_source__ = source
            # Only treat functions defined by this plugin as entrypoints.
            # Legacy plugins import userbot.events.register; that decorator must
            # never be mistaken for the plugin's own register() entrypoint.
            entry = next((
                getattr(module, n, None)
                for n in ("setup", "register", "plugin")
                if callable(getattr(module, n, None))
                and getattr(getattr(module, n, None), "__module__", None) == module.__name__
            ), None)
            if entry is not None:
                self._call_entry(entry)
            elif not self.registry.handlers.get(name):
                raise TypeError("Eklenti handler kaydetmedi; Ultroid dekoratörü veya setup(client, registry) gerekli.")
        except Exception:
            self.registry.remove_plugin(name)
            sys.modules.pop(module_name, None)
            raise
        finally:
            deactivate_legacy(token)
        self.modules[name] = module
        return True

    def unload(self, name):
        self._validate_name(name)
        module = self.modules.get(name)
        if module is None:
            return False
        try:
            teardown = getattr(module, "teardown", None)
            if callable(teardown):
                self._call_teardown(teardown)
        finally:
            self.registry.remove_plugin(name)
            self.modules.pop(name, None)
            sys.modules.pop(module.__name__, None)
        return True

    def _call_teardown(self, fn):
        if inspect.iscoroutinefunction(fn):
            raise TypeError("Asenkron teardown desteklenmiyor.")
        params = [p for p in inspect.signature(fn).parameters.values()
                  if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)]
        if len(params) >= 2:
            fn(self.client, self.registry)
        elif len(params) == 1:
            fn(self.client)
        else:
            fn()

    def reload(self, name):
        self._validate_name(name)
        path = self.folder / f"{name}.py"
        source = path.read_text(encoding="utf-8")
        self.validate_source(source, str(path))
        was_loaded = name in self.modules
        old_source = getattr(self.modules.get(name), "__bozkurt_source__", None)
        if was_loaded:
            self.unload(name)
        try:
            return self.load(name)
        except Exception:
            if was_loaded and old_source:
                path.write_text(old_source, encoding="utf-8")
                try:
                    self.load(name)
                except Exception:
                    log.exception("Önceki eklenti geri yüklenemedi: %s", name)
            raise

    async def install_url(self, name, url):
        self._validate_name(name)
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
            raise ValueError("Yalnızca HTTPS raw.githubusercontent.com veya gist.githubusercontent.com kabul edilir.")
        timeout = aiohttp.ClientTimeout(total=20)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url, allow_redirects=False) as response:
                if response.status != 200:
                    raise RuntimeError(f"İndirme başarısız: HTTP {response.status}")
                source = await response.text()
        if len(source.encode("utf-8")) > 200_000:
            raise ValueError("Eklenti 200 KB sınırını aşıyor.")
        self.validate_source(source, f"{name}.py")
        path, temp, backup = (self.folder / f"{name}.py", self.folder / f".{name}.install.tmp", self.folder / f".{name}.backup.tmp")
        old_source = path.read_text(encoding="utf-8") if path.exists() else None
        was_loaded = name in self.modules
        try:
            temp.write_text(source, encoding="utf-8")
            if old_source is not None:
                backup.write_text(old_source, encoding="utf-8")
            if was_loaded:
                self.unload(name)
            temp.replace(path)
            self.load(name)
        except Exception:
            if old_source is None:
                path.unlink(missing_ok=True)
            else:
                backup.replace(path)
                if was_loaded:
                    try:
                        self.load(name)
                    except Exception:
                        log.exception("Önceki eklenti geri yüklenemedi: %s", name)
            raise
        finally:
            temp.unlink(missing_ok=True)
            backup.unlink(missing_ok=True)
        return True
