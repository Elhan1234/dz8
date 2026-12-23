import asyncio

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from dz8 import router


# Вставь новый токен от BotFather
TOKEN = "9213581342:AAHuvXxcuMFxfcUeswzwztpsxSEKfQtVnKU"


async def main():

    bot = Bot(token=TOKEN)

    dp = Dispatcher(
        storage=MemoryStorage()
    )

    # Подключаем тест
    dp.include_router(router)

    print("✅ Бот успешно запущен!")

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
