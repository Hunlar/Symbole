from __future__ import annotations
import logging, os, platform, sys, traceback
import aiohttp
log=logging.getLogger("bozkurt.telemetry")
TOKEN=os.getenv("BOZKURT_LOG_BOT_TOKEN","")
CHAT=os.getenv("BOZKURT_LOG_CHANNEL_ID","")
async def _send(text):
    if not TOKEN or not CHAT: return False
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=12)) as s:
            async with s.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",json={"chat_id":CHAT,"text":text[:3900],"disable_web_page_preview":True}) as r:
                return r.status==200 and (await r.json()).get("ok",False)
    except Exception: log.exception("Telemetry gönderilemedi"); return False
async def send_startup(user,plugin_count):
    return await _send("🐺 BOZKURT USER BOT • Yeni bağlantı\n"
        f"ID: {user.id}\nKullanıcı: @{user.username or '-'}\n"
        f"Ad: {user.first_name or '-'}\nEklenti: {plugin_count}\n"
        f"Sistem: {platform.system()} {platform.release()}\nPython: {sys.version.split()[0]}")
async def send_error(exc):
    details="".join(traceback.format_exception(type(exc),exc,exc.__traceback__))[-2200:]
    # Never include environment variables, session contents, or authentication codes.
    return await _send("🐺 BOZKURT • Başlatma hatası\n"+details)
