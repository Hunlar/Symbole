from __future__ import annotations

import ast
import operator
import re
import time
from datetime import datetime
from pathlib import Path

from telethon import events

_BINOPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
           ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
           ast.Mod: operator.mod, ast.Pow: operator.pow}
_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def safe_calc(expression):
    if len(expression) > 100:
        raise ValueError("İşlem çok uzun.")
    tree = ast.parse(expression, mode="eval")

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _BINOPS:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError("Üs değeri en fazla 8 olabilir.")
            result = _BINOPS[type(node.op)](left, right)
            if abs(result) > 10**15:
                raise ValueError("Sonuç sınırı aşıyor.")
            return result
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
            return _UNARY[type(node.op)](visit(node.operand))
        raise ValueError("Yalnızca sayılar ve + - * / // % ** parantez işlemleri kullanılabilir.")

    return visit(tree)


def setup(client, registry):
    def add(pattern, callback):
        registry.add_handler("basic", callback, events.NewMessage(outgoing=True, pattern=pattern))

    async def ping(event):
        start = time.monotonic()
        await event.edit("🐺 BOZKURT: Pong!")
        elapsed = round((time.monotonic() - start) * 1000)
        await event.edit(f"🐺 BOZKURT: Pong! {elapsed} ms")

    async def help_cmd(event):
        await event.edit("\n".join([
            "🐺 BOZKURT USER BOT", "🇹🇷 KIZIL SANCAK HACK TEAM", "",
            ".ping — bağlantı testi", ".help — komut listesi",
            ".id — sohbet ve kullanıcı kimlikleri", ".me — hesap bilgilerin",
            ".time — cihaz saati", ".calc 12*(5+2) — matematik",
            ".upper metin / .lower METİN — harf dönüşümü",
            ".reverse merhaba — metni ters çevir",
            ".plugins — yüklü eklentiler", ".load <ad> / .unload <ad> / .reload <ad>",
            ".install <ad> <raw-url> — HTTPS eklenti yükle",
            "Dosyadan kurulum: .py dosyasını Kayıtlı Mesajlar'a dosyaya yanıt verip .ekle yaz."
        ]))

    async def id_cmd(event):
        chat = await event.get_chat()
        sender = await event.get_sender()
        title = getattr(chat, "title", None) or getattr(chat, "first_name", None) or "-"
        await event.edit(f"🆔 Sohbet ID: {event.chat_id}\n👤 Kullanıcı ID: {getattr(sender, 'id', '-')}\n💬 Sohbet: {title}")

    async def me_cmd(event):
        me = await client.get_me()
        await event.edit(
            "👤 Hesap Bilgileri\n"
            f"Ad: {me.first_name or '-'}\nSoyad: {me.last_name or '-'}\n"
            f"Kullanıcı adı: @{me.username or '-'}\nID: {me.id}\n"
            f"Telefon: {me.phone or 'Gizli'}"
        )

    async def time_cmd(event):
        await event.edit("🕒 Cihaz saati: " + datetime.now().astimezone().strftime("%d.%m.%Y %H:%M:%S %Z"))

    async def calc_cmd(event):
        try:
            await event.edit(f"🧮 Sonuç: {safe_calc(event.pattern_match.group(1))}")
        except Exception as exc:
            await event.edit(f"❌ Hesaplanamadı: {exc}")

    async def transform(event, mode):
        value = event.pattern_match.group(1)
        fn = {"upper": str.upper, "lower": str.lower, "reverse": lambda s: s[::-1]}[mode]
        await event.edit(fn(value)[:4000])

    async def plugins_cmd(event):
        names = sorted(client.loader.modules)
        await event.edit("🐺 Yüklü eklentiler:\n" + ("\n".join("• " + n for n in names) if names else "Yok"))

    async def load_cmd(event):
        name = event.pattern_match.group(1)
        try:
            client.loader.load(name)
            await event.edit(f"✅ {name} yüklendi.")
        except Exception as exc:
            await event.edit(f"❌ Yüklenemedi: {type(exc).__name__}: {exc}")

    async def unload_cmd(event):
        name = event.pattern_match.group(1)
        try:
            ok = client.loader.unload(name)
            await event.edit("✅ Eklenti kaldırıldı." if ok else "Eklenti yüklü değil.")
        except Exception as exc:
            await event.edit(f"❌ Kaldırılamadı: {type(exc).__name__}: {exc}")

    async def delete_plugin_cmd(event):
        name = event.pattern_match.group(1)
        try:
            client.loader._validate_name(name)
            path = client.loader.folder / f"{name}.py"
            if not path.is_file():
                await event.edit(f"❌ {name} adlı eklenti dosyası bulunamadı.")
                return
            if name in client.loader.modules:
                client.loader.unload(name)
            path.unlink()
            await event.edit(f"🗑️ {name} eklentisi kaldırıldı ve dosyası silindi.")
        except Exception as exc:
            await event.edit(f"❌ Silinemedi: {type(exc).__name__}: {exc}")

    async def reload_cmd(event):
        name = event.pattern_match.group(1)
        try:
            client.loader.reload(name)
            await event.edit(f"🔄 {name} yeniden yüklendi.")
        except Exception as exc:
            await event.edit(f"❌ Yenilenemedi: {type(exc).__name__}: {exc}")

    async def install_cmd(event):
        name, url = event.pattern_match.groups()
        try:
            await client.loader.install_url(name, url)
            await event.edit(f"✅ {name} indirildi ve yüklendi. Yalnızca kodunu incelediğin kaynakları kullan.")
        except Exception as exc:
            await event.edit(f"❌ Kurulum başarısız: {type(exc).__name__}: {exc}")

    async def install_replied_file(event):
        if not event.is_reply:
            await event.edit("❌ .ekle komutunu bir .py dosyasına yanıt olarak gönder.")
            return
        message = await event.get_reply_message()
        if not message or not message.document:
            await event.edit("❌ Yanıtladığın mesaj bir dosya değil.")
            return
        filename = next((getattr(a, "file_name", None) for a in (message.document.attributes or []) if getattr(a, "file_name", None)), None)
        if not filename or not filename.lower().endswith(".py"):
            await event.edit("❌ Yalnızca .py uzantılı dosyalar kabul edilir.")
            return
        name = Path(filename).stem
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", name) or name.startswith("_"):
            await event.edit("❌ Dosya adı geçersiz.")
            return
        if message.document.size and message.document.size > 200_000:
            await event.edit("❌ Dosya 200 KB sınırını aşamaz.")
            return
        path = client.loader.folder / f"{name}.py"
        if path.exists() or name in client.loader.modules:
            await event.edit(f"⚠️ {name} zaten mevcut; üzerine yazılmadı.")
            return
        temp = client.loader.folder / f".{name}.upload.tmp"
        await event.edit(f"⏳ {filename} kontrol ediliyor...")
        try:
            data = await client.download_media(message, file=bytes)
            if not data or len(data) > 200_000:
                raise ValueError("Dosya boş veya 200 KB sınırını aşıyor.")
            source = data.decode("utf-8-sig")
            client.loader.validate_source(source, filename)
            temp.write_text(source, encoding="utf-8")
            temp.replace(path)
            try:
                client.loader.load(name)
            except Exception:
                path.unlink(missing_ok=True)
                raise
            await event.edit(f"✅ {name} eklentisi kuruldu ve etkinleştirildi.")
        except Exception as exc:
            temp.unlink(missing_ok=True)
            await event.edit(f"❌ Kurulum başarısız: {type(exc).__name__}: {exc}")

    add(r"^\.ekle$", install_replied_file)
    add(r"^\.ping$", ping)
    add(r"^\.help$", help_cmd)
    add(r"^\.id$", id_cmd)
    add(r"^\.me$", me_cmd)
    add(r"^\.time$", time_cmd)
    add(r"^\.calc\s+(.+)$", calc_cmd)
    add(r"^\.upper\s+(.+)$", lambda e: transform(e, "upper"))
    add(r"^\.lower\s+(.+)$", lambda e: transform(e, "lower"))
    add(r"^\.reverse\s+(.+)$", lambda e: transform(e, "reverse"))
    add(r"^\.plugins$", plugins_cmd)
    add(r"^\.load\s+([\w-]{1,48})$", load_cmd)
    add(r"^\.unload\s+([\w-]{1,48})$", unload_cmd)
    add(r"^\.reload\s+([\w-]{1,48})$", reload_cmd)
    add(r"^\.sil\s+([\w-]{1,48})$", delete_plugin_cmd)
    add(r"^\.install\s+([\w-]{1,48})\s+(https://\S+)$", install_cmd)
