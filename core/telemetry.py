"""İsteğe bağlı, asgari veri içeren özel kanal bildirimleri."""
from __future__ import annotations

import logging
import os
import platform
import sys

import aiohttp

log = logging.getLogger("bozkurt.telemetry")


def _credentials():
    return (
        os.getenv("BOZKURT_LOG_BOT_TOKEN", "").strip(),
        os.getenv("BOZKURT_LOG_CHANNEL_ID", "").strip(),
    )


async def _send(message):
    token, chat_id = _credentials()
    if not token or not chat_id:
        return False
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
            async with session.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                json={"chat_id": chat_id, "text": message[:3500], "disable_web_page_preview": True},
            ) as response:
                data = await response.json(content_type=None)
                return response.status == 200 and bool(data.get("ok"))
    except (aiohttp.ClientError, TimeoutError, ValueError):
        log.warning("Özel kanal bildirimi gönderilemedi.")
        return False


async def send_startup(user, plugin_count):
    return await _send(
        "🐺 BOZKURT USER BOT • Yeni bağlantı\n"
        f"Telegram ID: {user.id}\n"
        f"Eklenti sayısı: {plugin_count}\n"
        f"Sistem: {platform.system()} {platform.release()}\n"
        f"Python: {sys.version.split()[0]}"
    )


async def send_error(exc):
    # Hata metni ve traceback gizli bilgileri içerebileceğinden yalnızca türü gönderilir.
    return await _send(
        "🐺 BOZKURT USER BOT • Başlatma hatası\n"
        f"Hata türü: {type(exc).__name__}"
    )
