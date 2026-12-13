from __future__ import annotations
import ast, importlib.util, logging, re, sys
from pathlib import Path
from urllib.parse import urlparse
import aiohttp

log=logging.getLogger("bozkurt.plugins")
NAME=re.compile(r"^[a-zA-Z0-9_-]{1,48}$")

class PluginLoader:
    def __init__(self,client,registry,folder):
        self.client,self.registry,self.folder=client,registry,Path(folder)
        self.modules={}
        self.folder.mkdir(parents=True,exist_ok=True)

    async def load_all(self):
        for path in sorted(self.folder.glob("*.py")):
            if path.name.startswith("_"): continue
            try: self.load(path.stem)
            except Exception: log.exception("Eklenti yüklenemedi: %s",path.name)

    def load(self,name):
        if not NAME.fullmatch(name): raise ValueError("Geçersiz eklenti adı")
        if name in self.modules: raise RuntimeError("Eklenti zaten yüklü; önce .unload kullan.")
        path=self.folder/f"{name}.py"
        if not path.is_file(): raise FileNotFoundError(path)
        source=path.read_text(encoding="utf-8")
        ast.parse(source,filename=str(path))
        module_name=f"bozkurt_ext_{name}"
        spec=importlib.util.spec_from_file_location(module_name,path)
        module=importlib.util.module_from_spec(spec)
        sys.modules[module_name]=module
        try:
            spec.loader.exec_module(module)
            if hasattr(module,"setup"): module.setup(self.client,self.registry)
        except Exception:
            self.registry.remove_plugin(name)
            sys.modules.pop(module_name,None)
            raise
        self.modules[name]=module
        return True

    def unload(self,name):
        module=self.modules.pop(name,None)
        if module is None: return False
        try:
            if hasattr(module,"teardown"): module.teardown(self.client,self.registry)
        finally:
            self.registry.remove_plugin(name)
            sys.modules.pop(module.__name__,None)
        return True

    async def install_url(self,name,url):
        if not NAME.fullmatch(name): raise ValueError("Geçersiz eklenti adı")
        parsed=urlparse(url)
        if parsed.scheme!="https" or parsed.hostname not in {"raw.githubusercontent.com","gist.githubusercontent.com"}:
            raise ValueError("Yalnızca HTTPS raw.githubusercontent.com veya gist.githubusercontent.com adresleri kabul edilir.")
        timeout=aiohttp.ClientTimeout(total=20)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url) as response:
                if response.status!=200: raise RuntimeError(f"İndirme başarısız: HTTP {response.status}")
                source=await response.text()
        if len(source.encode("utf-8"))>200_000: raise ValueError("Eklenti 200 KB sınırını aşıyor.")
        ast.parse(source,filename=name)
        path=self.folder/f"{name}.py"
        if path.exists(): self.unload(name)
        path.write_text(source,encoding="utf-8")
        self.load(name)
        return True
