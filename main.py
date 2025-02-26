import logging
import asyncio
from aiogram import Dispatcher
from handlers.main_handlers import MainRouter
from handlers.fortnite_handlers import FortRouter
from handlers.adminPanel_handlers import AdminPanelRouter
from handlers.profilePayment_handlers import ProfileRouter, app  # Импортируем FastAPI
from db_handler.models import create_tables
from config import subscription_middleware, bot
import uvicorn

dp = Dispatcher()

async def start_bot():
    """Запуск бота"""
    await create_tables()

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

async def run_api():
    """Запуск FastAPI"""
    config = uvicorn.Config(app, host="0.0.0.0", port=8000, lifespan="on")
    server = uvicorn.Server(config)
    try:
        await server.serve()
    except asyncio.CancelledError:
        logging.info("API остановлен")

async def main():
    """Запуск бота и API"""
    bot_task = asyncio.create_task(start_bot())
    api_task = asyncio.create_task(run_api())

    try:
        await asyncio.gather(bot_task, api_task)
    except asyncio.CancelledError:
        logging.info("Завершаем процессы...")
        bot_task.cancel()
        api_task.cancel()
        await asyncio.gather(bot_task, api_task, return_exceptions=True)
    finally:
        logging.info("Бот и API корректно завершены.")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    loop = asyncio.get_event_loop()
    
    try:
        print("🚀 Бот и API запущены!")
        loop.run_until_complete(main())
    except KeyboardInterrupt:
        print("\n⛔ Выключаем...")
    finally:
        loop.stop()
        loop.close()
        print("✅ Все процессы завершены корректно.")
