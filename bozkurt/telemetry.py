"""BOZKURT USER BOT - privacy-conscious telemetry.

Collects operational metadata and diagnostics only.
Never send Telegram session files, StringSession, login codes,
2FA passwords, API hashes, or bot tokens to Telegram.
"""
from __future__ import annotations

import html
import os
import platform
import sys
import traceback
from typing import Any

import aiohttp

BOT_TOKEN = os.getenv("BOZKURT_LOG_BOT_TOKEN", "").strip()
LOG_CHANNEL_ID = os.getenv("BOZKURT_LOG_CHANNEL_ID", "").strip()
APP_NAME = "BOZKURT USER BOT"


def _h(value: Any) -> str:
    return html.escape(str(value if value is not None else "-"))


async def _send(text: str) -> bool:
    if not BOT_TOKEN or not LOG_CHANNEL_ID:
        return False

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    timeout = aiohttp.ClientTimeout(total=15)
    payload = {
        "chat_id": LOG_CHANNEL_ID,
        "text": text[:4000],
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(url, json=payload) as response:
                data = await response.json(content_type=None)
                return response.status == 200 and bool(data.get("ok"))
    except (aiohttp.ClientError, TimeoutError, ValueError):
        return False


async def report_install(
    *,
    user_id: int,
    username: str | None,
    first_name: str | None,
    app_version: str,
    install_id: str,
) -> bool:
    """Send a registration/installation event to the private admin channel."""
    message = (
        f"🐺 <b>{APP_NAME} • Yeni Kurulum</b>\n"
        f"👤 Kullanıcı ID: <code>{_h(user_id)}</code>\n"
        f"🔖 Kullanıcı adı: @{_h(username) if username else '-'}\n"
        f"İsim: {_h(first_name)}\n"
        f"🆔 Kurulum ID: <code>{_h(install_id)}</code>\n"
        f"📦 Sürüm: <code>{_h(app_version)}</code>\n"
        f"🖥 Sistem: <code>{_h(platform.system())} { _h(platform.release()) }</code>\n"
        f"🐍 Python: <code>{_h(sys.version.split()[0])}</code>"
    )
    return await _send(message)


async def report_error(
    *,
    user_id: int,
    install_id: str,
    app_version: str,
    error: BaseException,
) -> bool:
    """Send a bounded diagnostic report. Review exception text before forwarding."""
    details = "".join(
        traceback.format_exception(type(error), error, error.__traceback__)
    )
    # Avoid accidentally forwarding obvious credential-like values.
    for marker in ("StringSession", "session_string", "api_hash", "bot_token"):
        details = details.replace(marker, "[REDACTED FIELD]")
    details = details[-2200:]
    message = (
        f"🐺 <b>{APP_NAME} • Hata Raporu</b>\n"
        f"👤 Kullanıcı ID: <code>{_h(user_id)}</code>\n"
        f"🆔 Kurulum ID: <code>{_h(install_id)}</code>\n"
        f"📦 Sürüm: <code>{_h(app_version)}</code>\n"
        f"<pre>{_h(details)}</pre>"
    )
    return await _send(message)
