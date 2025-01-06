import os
import aiogram
import asyncio
import logging
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from handlers.handlers import router


async def main():
    # Загружаем переменные из .env
    load_dotenv()

    # Получаем токен из переменной окружения
    token = os.getenv('TOKEN')
    if not token:
        raise ValueError("Переменная окружения 'TOKEN' не найдена или пуста!")

    # Создаём диспетчер и бота
    bot = Bot(token=token)
    dp = Dispatcher()

    # Подключаем роутер
    dp.include_router(router)

    # Запускаем polling
    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        print("bot ON")
        asyncio.run(main())
    except KeyboardInterrupt:
        print("bot OFF")
