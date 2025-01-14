import asyncio
import logging

from handlers.main_handlers import MainRouter
from handlers.fortnite_handlers import FortRouter
from handlers.adminPanel_handlers import AdminPanelRouter
from handlers.profilePayment_handlers import ProfileRouter
from middlewares.main_middlewares import SubscriptionMiddleware
from db_handler.models import create_tables
from config import *
from filters.utils import dp, bot

async def main():
    await create_tables()

    dp.message.middleware(SubscriptionMiddleware(bot, ChannelID))
    dp.callback_query.middleware(SubscriptionMiddleware(bot, ChannelID))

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
