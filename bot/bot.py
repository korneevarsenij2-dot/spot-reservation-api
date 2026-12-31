import asyncio
import os
import aiohttp
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

BOT_TOKEN = "8578751274:AAH3EG2WoQAEA2wCkYfByIpJAhQLRc0SEPk"
API_URL = "http://127.0.0.1:8000"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def start(message: types.Message):
 await message.answer(
"Привет! Я бот для бронирования.\n"
"Доступные команды:\n"
"/products — список товаров"
)

@dp.message(Command("products"))
async def products(message: types.Message):
 async with aiohttp.ClientSession() as session:
  async with session.get(f"{API_URL}/products") as resp:
   if resp.status != 200:
    await message.answer(f"Ошибка API: {resp.status}")
    return
  data = await resp.json()

 if not data:
    await message.answer("Товаров пока нет.")
    return

lines = [f"{p['name']} — {p['price']}₽ (осталось: {p['stock']})" for p in data]
await message.answer("Товары:\n" + "\n".join(lines))
 async def main():
  await dp.start_polling(bot)

  if __name__ == "__main__":
    asyncio.run(main())