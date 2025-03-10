import os
from aiogram import Bot 
from dotenv import load_dotenv
from middlewares.main_middlewares import SubscriptionMiddleware 

logoPath = "img/logo.png"
adm = "img/adminLogo.png"
profile = "img/profile.png"
balance = "img/balance.png"
support = "img/support.png"
ChannelID = "@Fortbucks_shop"
vbucks_present = "image/other_img/vbucks_present.jpg"

payment = [{'card': "0000 0000 0000 0000", 'card_name': 'Артем В.', 'bank': 'Райффайзен'},
           {'card': "0000 0000 0000 0000", 'card_name': 'Артем В.', 'bank': 'Т-банк'}]

VBUCKS_WELL = 55

GREETING_MESSAGE = (
    "Здравствуйте!\n\n"
    "Видим ваш заказ :)\n"
    "Пожалуйста, предоставьте ваши данные от аккаунта Epic Games в формате <code>логин:пароль</code> для смены региона.\n\n"
    "Ожидаем вашего ответа. Заранее спасибо!"
)

EMAIL_CODE_LOGIN = "📩 Отправьте код с почты, пожалуйста"

EMAIL_CODE_REGION_CHANGE = "Спасибо! И ещё один, пожалуйста (нужен для смены региона)"

FAREWELL_MESSAGE = (
    "Готово, заказ выполнен, из аккаунта вышли)\n\n"
    "Спасибо, что выбрали нас!\n"
    "Приятной игры!\n\n"
    "<b>Очень просим</b> оставить отзыв с картинкой в <a href='https://t.me/fortbucks_reviews'>@fortbucks_reviews</a>, "
    "Начислим <b>25 бонусных рублей</b> на баланс профиля в боте!"
)

load_dotenv()
BOT_TOKEN = os.getenv('TOKEN')
bot = Bot(token=BOT_TOKEN)
load_dotenv()
POSTGRESQL_URL = os.getenv('POSTGRESQL_URL')

subscription_middleware = SubscriptionMiddleware(bot, ChannelID)