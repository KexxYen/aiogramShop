from aiogram import Bot, Dispatcher
import os
from dotenv import load_dotenv
from middlewares.main_middlewares import SubscriptionMiddleware
from config import *

load_dotenv()
tokenBot = os.getenv('TOKEN')

bot = Bot(token="REDACTED_TELEGRAM_TOKEN")
dp = Dispatcher()

subscription_middleware = SubscriptionMiddleware(bot, ChannelID)
