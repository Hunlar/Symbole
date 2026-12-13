# 🐺 BOZKURT USER BOT
**KIZIL SANCAK HACK TEAM**

Telethon tabanlı, kullanıcının kendi cihazında çalışan kişisel Telegram userbot iskeleti.

## Platformlar
- Android: Termux
- Windows: Python
- Linux: Python

## Kurulum
1. Telegram API bilgilerini https://my.telegram.org adresinden al.
2. Depoyu cihazına indir.
3. Termux'ta `bash setup_termux.sh`; Windows PowerShell'de `setup_windows.ps1` çalıştır. Bu adımlar depoyu indirip bağımlılıkları kurar.
4. `.env.example` dosyasını `.env` olarak kopyala ve `TG_API_ID`, `TG_API_HASH` değerlerini gir.
5. `python main.py` (Windows: `py main.py`) çalıştır. İlk girişte Telegram telefon numarası, giriş kodu ve varsa 2FA parolası terminalde istenir. Bunları kimseyle paylaşma.
6. İsteğe bağlı `OWNER_ID` alanı ile yalnızca kendi hesabında çalışmasını kilitle.

## Komutlar
- `.ping` bağlantı testi
- `.help` yardım
- `.plugins` eklentiler
- `.load <ad>`, `.unload <ad>`, `.reload <ad>`
- `.install <ad> <raw-github-url>` HTTPS raw GitHub/Gist adresinden eklenti indirir.

## Eklenti geliştirme
Yeni Python dosyasını `plugins/` klasörüne koy. Her eklenti şu arayüzü kullanır:

```python
from telethon import events

def setup(client, registry):
    @client.on(events.NewMessage(outgoing=True, pattern=r"^\\.merhaba$"))
    async def merhaba(event):
        await event.edit("Merhaba!")
```

İsteğe bağlı `teardown(client, registry)` fonksiyonu kaldırılırken çağrılır.
Eklentiler Python kodudur ve userbot hesabının yetkileriyle çalışır. Yalnızca kodunu incelediğin, güvendiğin kaynaklardan kur.

## Yönetim kayıtları
İsteğe bağlı özel kanal bildirimi `BOZKURT_LOG_BOT_TOKEN` ve
`BOZKURT_LOG_CHANNEL_ID` ile etkinleşir. Kurulum/teknik hata meta verileri
gönderilir; Telegram oturum dosyası, StringSession, giriş kodu, 2FA parolası,
API hash veya bot tokenı raporlanmaz.

## Güvenlik
- `.env` ve `*.session` dosyalarını kimseyle paylaşma.
- Gerçek API bilgilerini GitHub'a yükleme.
- Oturum dosyası Telegram hesabına erişim sağlayabilir; cihazında sakla.
- Bu proje yerel çalışır; Heroku/VPS zorunlu değildir.
