import os
import aiogram
import asyncio
import logging
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher

from handlers.main_handlers import MainRouter
from handlers.fortnite_handlers import FortRouter
from handlers.adminPanel_handlers import AdminPanelRouter
from handlers.profilePayment_handlers import ProfileRouter
from db_handler.models import create_tables

async def main():
    await create_tables()
    load_dotenv()
    tokenBot = os.getenv('TOKEN')

    bot = Bot(token=tokenBot)
    dp = Dispatcher()

    dp.include_router(MainRouter)
    dp.include_router(FortRouter)
    dp.include_router(AdminPanelRouter)
    dp.include_router(ProfileRouter)

    await dp.start_polling(bot)



if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        print("bot ON")
        asyncio.run(main())
    except KeyboardInterrupt:
        print("bot OFF")
