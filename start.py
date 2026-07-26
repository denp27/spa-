import asyncio
import logging
import requests

from telethon import TelegramClient
from telethon.errors import (
    PeerFloodError,
    FloodWaitError,
    UserBannedInChannelError,
)

logging.basicConfig(
    filename="client.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

API_ID = 12345678
API_HASH = "YOUR_API_HASH"

BOT_TOKEN = "YOUR_BOT_TOKEN"
ADMIN_ID = 123456789

client = TelegramClient("session", API_ID, API_HASH)


def notify(text: str):
    try:
        requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            json={
                "chat_id": ADMIN_ID,
                "text": text,
            },
            timeout=10,
        )
    except Exception as e:
        logging.error(f"Ошибка уведомления: {e}")


async def send_message(username: str, text: str):
    try:
        await client.send_message(username, text)
        logging.info(f"Сообщение отправлено {username}")

    except PeerFloodError:
        logging.warning("PeerFloodError")
        notify(
            "⚠️ Аккаунт получил ограничение PeerFlood.\n"
            "Требуется проверка оператором."
        )
        return False

    except FloodWaitError as e:
        logging.warning(f"FloodWait {e.seconds}s")
        notify(f"⏳ FloodWait: {e.seconds} сек.")
        await asyncio.sleep(e.seconds)
        return False

    except UserBannedInChannelError:
        logging.warning("UserBannedInChannel")
        notify("🚫 Аккаунт не может писать в этот чат.")
        return False

    except Exception as e:
        logging.exception(e)
        notify(f"❌ Ошибка: {e}")
        return False

    return True


async def main():
    await client.start()

    me = await client.get_me()
    logging.info(f"Авторизован как {me.id} ({me.first_name})")

    ok = await send_message("username", "Привет!")

    if not ok:
        logging.info("Отправка не выполнена.")


with client:
    client.loop.run_until_complete(main())
