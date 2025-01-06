import os
import aiogram
import asyncio
import logging
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from handlers.main_handlers import router


async def main():
    load_dotenv()

    token = os.getenv('TOKEN')

    bot = Bot(token=token)
    dp = Dispatcher()

    dp.include_router(router)

    await dp.start_polling(bot)



if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        print("bot ON")
        asyncio.run(main())
    except KeyboardInterrupt:
        print("bot OFF")
