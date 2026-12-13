# 🐺 BOZKURT USER BOT
### 🇹🇷 KIZIL SANCAK HACK TEAM

Telethon tabanlı, her kullanıcının kendi cihazında ve kendi Telegram hesabında çalışan modüler userbot. Oturum dosyası cihazdan dışarı gönderilmez.

## Platformlar
- Android: Termux
- Windows: PowerShell
- Linux: Bash / Python 3.10+

## Hızlı kurulum

### Android / Termux
Termux'u güvenilir F-Droid kaynağından kur. Ardından:
    pkg update -y && pkg install -y git python
    git clone https://github.com/Hunlar/Symbole.git
    cd Symbole
    bash setup_termux.sh

### Windows
PowerShell'de:
    Set-ExecutionPolicy -Scope Process Bypass
    irm https://raw.githubusercontent.com/Hunlar/Symbole/main/setup_windows.ps1 | iex

### Linux
    git clone https://github.com/Hunlar/Symbole.git
    cd Symbole
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env

## İlk çalıştırma
1. https://my.telegram.org adresinden kendi Telegram API ID ve API Hash bilgilerini al.
2. .env.example dosyasını .env olarak kopyala.
3. TG_API_ID ve TG_API_HASH alanlarını doldur. OWNER_ID isteğe bağlıdır.
4. python main.py (Windows: py main.py) çalıştır.
5. Telefon numarası, Telegram giriş kodu ve varsa 2FA parolasını yalnızca terminale gir.

Giriş kodunu, 2FA parolanı veya *.session dosyanı kimseye gönderme. Oturum dosyası cihazında kalmalıdır.

## Komutlar
| Komut | İşlev |
|---|---|
| .ping | Bağlantı testi |
| .help | Yardım |
| .id | Sohbet ve kullanıcı ID bilgisi |
| .me | Hesap bilgilerin |
| .time | Cihazın yerel saati |
| .calc 12*(5+2) | Güvenli matematik hesabı |
| .upper metin / .lower METİN | Harf dönüşümü |
| .reverse merhaba | Metni ters çevir |
| .plugins | Yüklü eklentiler |
| .load ad / .unload ad / .reload ad | Eklenti yönetimi |
| .install ad HTTPS_RAW_URL | Raw GitHub/Gist üzerinden eklenti kur |

Komutlar varsayılan olarak yalnızca kendi gönderdiğin mesajlarda çalışır.


## Telegram'dan dosya ile eklenti kurma
1. Kurmak istediğin eklentinin `.py` dosyasını Telegram'da **Kayıtlı Mesajlar** sohbetine gönder.
2. Gönderirken açıklama/caption alanına tam olarak `.plugin` yaz.
3. Userbot dosyayı kontrol eder, `plugins/` klasörüne kaydeder ve yükler.
4. Sonucu aynı mesajın üzerinde bildirir. `.plugins` komutuyla kontrol edebilirsin.

Yalnızca kendi Kayıtlı Mesajlar sohbetine gönderilen, `.plugin` açıklamalı, en fazla 200 KB boyutundaki `.py` dosyaları işlenir. Dosya adı eklenti adı olarak kullanılır. Aynı isimde dosya varsa üzerine yazılmaz. Python eklentileri hesabının yetkileriyle çalışabildiğinden kodunu incelemeden kurma.

## Eklenti geliştirme
plugins/ornek.py dosyası:
    from telethon import events

    def setup(client, registry):
        async def merhaba(event):
            await event.edit("Merhaba!")
        registry.add_handler("ornek", merhaba,
            events.NewMessage(outgoing=True, pattern=r"^\\.merhaba$"))

Eklentiler tam Python kodudur ve Telegram hesabının yetkileriyle çalışır. Kaynağını incelemediğin eklentiyi kurma.

## Özel kanal bildirimi (isteğe bağlı)
BOZKURT_LOG_BOT_TOKEN ve BOZKURT_LOG_CHANNEL_ID ayarlanırsa yalnızca bağlantı ve hata türü bildirimi gönderilir. Mesajlar, rehber, oturum dosyası, giriş kodu, 2FA parolası ve API bilgileri gönderilmez.

## Güvenlik ve sınırlar
- .env, *.session ve oturum yedeklerini paylaşma veya GitHub'a yükleme.
- Her kullanıcı kendi API bilgilerini ve kendi oturumunu kullanır.
- Proje yerel çalışır; Heroku/VPS gerekmez.
- Merkezi kullanıcı kaydı, uzaktan ban/izin yönetimi ve web paneli ayrı bir sürekli çalışan backend gerektirir; bu yerel sürümde bulunmaz.
- Eklentiler Python kodudur: yüklemek, eklentiye hesabın ve cihazın yetkilerini vermektir.

## Testler
    python -m unittest discover -s tests -v
