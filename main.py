from __future__ import annotations

import asyncio
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from telethon import TelegramClient

from core.loader import PluginLoader
from core.registry import CommandRegistry
from core.telemetry import send_startup, send_error

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
log = logging.getLogger("bozkurt")


def required(name):
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"{name} .env dosyasında tanımlanmalı.")
    return value


async def main():
    try:
        api_id = int(required("TG_API_ID"))
    except ValueError as exc:
        raise RuntimeError("TG_API_ID sayısal olmalı.") from exc
    api_hash = required("TG_API_HASH")
    session_name = os.getenv("SESSION_NAME", "bozkurt").strip() or "bozkurt"
    session_path = (ROOT / session_name).resolve()
    if ROOT not in session_path.parents:
        raise RuntimeError("SESSION_NAME proje klasörü dışına çıkamaz.")

    client = TelegramClient(str(session_path), api_id, api_hash)
    try:
        await client.start()
        me = await client.get_me()
        owner_id = os.getenv("OWNER_ID", "").strip()
        if owner_id and (not owner_id.isdigit() or int(owner_id) != me.id):
            raise RuntimeError("Giriş yapılan hesap OWNER_ID ile eşleşmiyor.")

        registry = CommandRegistry(client)
        loader = PluginLoader(client, registry, ROOT / "plugins")
        client.registry = registry
        client.loader = loader
        await loader.load_all()
        await send_startup(me, len(loader.modules))
        log.info("BOZKURT USER BOT aktif: %s (%s)", me.username or me.first_name, me.id)
        await client.run_until_disconnected()
    finally:
        if client.is_connected():
            await client.disconnect()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info("BOZKURT USER BOT kapatıldı.")
    except Exception as exc:
        log.exception("Başlatma hatası")
        try:
            awaitable = send_error(exc)
            asyncio.run(awaitable)
        except Exception:
            log.warning("Hata bildirimi gönderilemedi.")
        raise
