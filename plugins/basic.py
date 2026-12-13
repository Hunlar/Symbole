from telethon import events
import time

def setup(client, registry):
    def add(pattern, callback):
        registry.add_handler("basic", callback, events.NewMessage(outgoing=True, pattern=pattern))

    async def ping(event):
        start=time.monotonic()
        await event.edit(f"🐺 BOZKURT: Pong! {round((time.monotonic()-start)*1000)} ms")

    async def help_cmd(event):
        lines=["🐺 BOZKURT USER BOT","", ".ping — bağlantı testi",
        ".help — komut listesi",".plugins — yüklü eklentiler",
        ".load <ad> — yerel eklenti yükle",".unload <ad> — eklentiyi kaldır",
        ".reload <ad> — yeniden yükle",".install <ad> <raw-url> — HTTPS eklenti yükle"]
        await event.edit("\\n".join(lines))

    async def plugins_cmd(event):
        names=sorted(client.loader.modules)
        await event.edit("🐺 Yüklü eklentiler:\\n"+("\\n".join("• "+n for n in names) if names else "Yok"))

    async def load_cmd(event):
        name=event.pattern_match.group(1)
        try: client.loader.load(name); await event.edit(f"✅ {name} yüklendi.")
        except Exception as e: await event.edit(f"❌ Yüklenemedi: {type(e).__name__}: {e}")

    async def unload_cmd(event):
        name=event.pattern_match.group(1)
        await event.edit("✅ Eklenti kaldırıldı." if client.loader.unload(name) else "Eklenti yüklü değil.")

    async def reload_cmd(event):
        name=event.pattern_match.group(1)
        try:
            client.loader.unload(name); client.loader.load(name)
            await event.edit(f"🔄 {name} yeniden yüklendi.")
        except Exception as e: await event.edit(f"❌ Yenilenemedi: {type(e).__name__}: {e}")

    async def install_cmd(event):
        name,url=event.pattern_match.groups()
        try:
            await client.loader.install_url(name,url)
            await event.edit(f"✅ {name} indirildi ve yüklendi. Yalnızca güvendiğin kaynaklardan eklenti kur.")
        except Exception as e: await event.edit(f"❌ Kurulum başarısız: {type(e).__name__}: {e}")

    add(r"^\\.ping$", ping)
    add(r"^\\.help$", help_cmd)
    add(r"^\\.plugins$", plugins_cmd)
    add(r"^\\.load\\s+(\\w[\\w-]{0,47})$", load_cmd)
    add(r"^\\.unload\\s+(\\w[\\w-]{0,47})$", unload_cmd)
    add(r"^\\.reload\\s+(\\w[\\w-]{0,47})$", reload_cmd)
    add(r"^\\.install\\s+(\\w[\\w-]{0,47})\\s+(https://\\S+)$", install_cmd)
