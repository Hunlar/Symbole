from __future__ import annotations
import asyncio
import logging
import os
from pathlib import Path
from telethon import TelegramClient, events
from telethon.errors import SessionPasswordNeededError
from dotenv import load_dotenv
from core.loader import PluginLoader
from core.registry import CommandRegistry
from core.telemetry import send_startup, send_error

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
logging.basicConfig(level=os.getenv("LOG_LEVEL","INFO"), format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
log=logging.getLogger("bozkurt")

def required(name):
    value=os.getenv(name)
    if not value: raise RuntimeError(f"{name} .env dosyasında tanımlanmalı")
    return value

async def main():
    api_id=int(required("TG_API_ID"))
    api_hash=required("TG_API_HASH")
    session=os.getenv("SESSION_NAME","bozkurt")
    client=TelegramClient(str(ROOT/session),api_id,api_hash)
    await client.start()
    me=await client.get_me()
    if os.getenv("OWNER_ID") and int(os.getenv("OWNER_ID")) != me.id:
        raise RuntimeError("Giriş yapılan hesap OWNER_ID ile eşleşmiyor.")
    registry=CommandRegistry(client)
    loader=PluginLoader(client,registry,ROOT/"plugins")
    await loader.load_all()
    client.registry=registry
    client.loader=loader
    await send_startup(me, len(registry.commands))
    log.info("BOZKURT USER BOT aktif: %s (%s)", me.username, me.id)
    try:
        await client.run_until_disconnected()
    finally:
        await client.disconnect()

if __name__=="__main__":
    try: asyncio.run(main())
    except KeyboardInterrupt: pass
    except Exception as exc:
        logging.exception("Başlatma hatası")
        try: asyncio.run(send_error(exc))
        except Exception: pass
        raise
