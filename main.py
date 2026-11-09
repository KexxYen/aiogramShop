import logging
import asyncio
from aiogram import Dispatcher
from handlers.main_handlers import MainRouter
from handlers.fortnite_handlers import FortRouter
from handlers.adminPanel_handlers import AdminPanelRouter
from handlers.profilePayment_handlers import ProfileRouter
from db_handler.models import create_tables
from db_handler.requests_db import ensure_admins
from config import ADMIN_IDS, subscription_middleware, bot


dp = Dispatcher()

async def main():
    """Запуск бота"""
    await create_tables()
    await ensure_admins(ADMIN_IDS)

    dp.message.middleware(subscription_middleware)
    dp.callback_query.middleware(subscription_middleware)

    dp.include_router(MainRouter)
    dp.include_router(FortRouter)
    dp.include_router(ProfileRouter)
    dp.include_router(AdminPanelRouter)
  
    try:
        await dp.start_polling(bot)
    except asyncio.CancelledError:
        logging.info("Бот остановлен")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    try:
        print("Бот и API запущены!")
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Выключаем...")
