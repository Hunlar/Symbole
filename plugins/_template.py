"""Yeni eklenti oluşturmak için bu dosyayı kopyalayıp adını değiştirin.

Eklentiler tam Python kodudur ve hesabınızın tüm Telegram yetkileriyle çalışır.
Yalnızca incelediğiniz kodları yükleyin.
"""
from telethon import events


def setup(client, registry):
    async def example(event):
        await event.edit("🐺 BOZKURT eklentisi çalışıyor.")

    registry.add_handler(
        "example",
        example,
        events.NewMessage(outgoing=True, pattern=r"^\.example$")
    )


def teardown(client, registry):
    """Eklenti kaldırılırken ek temizlik gerekiyorsa burada yapın."""
    pass
