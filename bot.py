import os
import asyncio
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message, WebAppInfo
from aiogram.utils.keyboard import InlineKeyboardBuilder

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
WEBAPP_URL = os.getenv("WEBAPP_URL")

if not BOT_TOKEN:
    raise SystemExit("BOT_TOKEN is not set")
if not WEBAPP_URL:
    raise SystemExit("WEBAPP_URL is not set")

bot = Bot(BOT_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def cmd_start(message: Message):
    kb = InlineKeyboardBuilder()
    kb.button(text="💀 Открыть", web_app=WebAppInfo(url=WEBAPP_URL))
    await message.answer(
        "👋 Привет! Хочешь взломать обидчика?\n\n"
        "Нажми кнопку ниже:",
        reply_markup=kb.as_markup()
    )

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
