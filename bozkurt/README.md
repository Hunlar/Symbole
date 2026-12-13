# BOZKURT USER BOT — Telemetry starter

This module sends installation metadata and diagnostic reports to a private
Telegram channel owned by the project administrator.

## Captured
- Telegram numeric user ID, username and first name
- Local install ID and application version
- Operating system and Python version
- Error traceback for support diagnostics

## Not collected or transmitted
Telegram `.session` files, StringSession values, login codes, 2FA passwords,
API hashes, bot tokens, message contents, contacts, or private chats.

## Setup
1. Create a dedicated Telegram bot with BotFather.
2. Add that bot to the private log channel and grant permission to post.
3. Set `BOZKURT_LOG_BOT_TOKEN` and `BOZKURT_LOG_CHANNEL_ID` as environment variables.
4. Install dependencies with `pip install -r requirements.txt`.
5. Import `report_install` after a successful local setup and call
   `report_error` from the application's top-level error handler.

Do not put real tokens in this repository. Diagnostic reports should be reviewed
before forwarding and should not contain credentials or session material.
