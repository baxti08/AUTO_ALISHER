import asyncio
import logging
import os

import aiosqlite
from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import FSInputFile, Message

# --- Config ---
BOT_TOKEN = os.getenv("8989646791:AAEqigbaseke0qN-Sva7uCFMy8U9u9MeEPQ")  # set this in Railway / your environment
DB_PATH = "users.db"
PHOTO_PATH = "photo.jpg"

# --- The reply (HTML formatting: bold = <b>, strikethrough = <s>) ---
CAPTION = (
    "Yana bir bor ishonch bildirayotganiz uchun rahmat🙌\n"
    "🔥Avvalgi kursdagi barcha va'dalar bajarildi. Yangi oyda ham to'liq yangi "
    "materiallar bilan ishlab, natijangizni ko'tarishga yordam beramiz.\n"
    "<b>⚡️SIZ LOYAL O'QUVCHI BO'LGANIZ UCHUN KURS NARXI:</b> <s>397.000</s> "
    "emas, bugun atiga 247.000 bo'ladi.\n"
    "Bu juda affordable narx. Hoziroq quyidagi karta raqamga to'lov qilib, "
    "skrinshot yuboring — sizni kursga qo'shamiz👇\n"
    "<b>Karta raqam -</b> 5614 6821 0547 9416 Alisher Abduvohobov✅\n"
    "Natija oyida ko'rishguncha!"
)

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()


def is_trigger(text: str) -> bool:
    """True if the message contains the symbol '+' or the word 'plus'."""
    return "+" in text or "plus" in text.lower()


async def init_db() -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("CREATE TABLE IF NOT EXISTS sent (user_id INTEGER PRIMARY KEY)")
        await db.commit()


async def already_sent(user_id: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT 1 FROM sent WHERE user_id = ?", (user_id,)) as cur:
            return await cur.fetchone() is not None


async def mark_sent(user_id: int) -> None:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT OR IGNORE INTO sent (user_id) VALUES (?)", (user_id,))
        await db.commit()


# Only private chats (DMs), only messages that have text
@dp.message(F.chat.type == "private", F.text)
async def on_message(message: Message) -> None:
    if not is_trigger(message.text):
        return

    user_id = message.from_user.id
    if await already_sent(user_id):
        return  # already replied to this user once

    await message.answer_photo(photo=FSInputFile(PHOTO_PATH), caption=CAPTION)
    await mark_sent(user_id)


async def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is not set.")
    await init_db()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
