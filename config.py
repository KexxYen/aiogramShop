import os

from aiogram import Bot
from dotenv import load_dotenv

from middlewares.main_middlewares import SubscriptionMiddleware

load_dotenv()

def required_env(name: str) -> str:
    value = os.getenv(name)
    if not value or not value.strip():
        raise RuntimeError(f"Не задана переменная окружения {name}")
    return value.strip()

BOT_TOKEN = required_env("TOKEN")
POSTGRESQL_URL = required_env("POSTGRESQL_URL")
PAYPALYCH_API_KEY = os.getenv("PAYPALYCH_API_KEY", "").strip()
PAYPALYCH_SHOP_ID = os.getenv("PAYPALYCH_SHOP_ID", "").strip()
PAYPALYCH_SIGNATURE_TOKEN = os.getenv("PAYPALYCH_SIGNATURE_TOKEN", "").strip() or PAYPALYCH_API_KEY

try:
    ADMIN_IDS = {
        int(admin_id.strip())
        for admin_id in os.getenv("ADMIN_IDS", "").split(",")
        if admin_id.strip()
    }
except ValueError as error:
    raise RuntimeError("ADMIN_IDS должен содержать Telegram ID через запятую") from error

bot = Bot(token=BOT_TOKEN)


logoPath = "materials/other_img/logo.png"
adm = "materials/other_img/adminLogo.png"
profile = "materials/other_img/profile.png"
balance = "materials/other_img/balance.png"
support = "materials/other_img/support.png"
products = "materials/other_img/products.png"
ChannelID = required_env("CHANNEL_ID")
vbucks_present = "materials/other_img/vbucks_present.jpg"

VBUCKS_WELL = 55

card_number = os.getenv("CARD_NUMBER", "").strip()
card_name = os.getenv("CARD_NAME", "").strip()
card_bank = os.getenv("CARD_BANK", "").strip()
payment = (
    [{"card": card_number, "card_name": card_name, "bank": card_bank}]
    if card_number and card_name and card_bank
    else []
)

GREETING_MESSAGE = (
    "Здравствуйте!\n\n"
    "Видим ваш заказ :)\n"
    "Пожалуйста, предоставьте ваши данные от аккаунта Epic Games в формате <code>логин:пароль</code> для смены региона.\n\n"
    "Ожидаем вашего ответа. Заранее спасибо!"
)

FAREWELL_MESSAGE = (
    "Готово, заказ выполнен, из аккаунта вышли)\n\n"
    "Спасибо, что выбрали нас!\n"
    "Приятной игры!"
)

subscription_middleware = SubscriptionMiddleware(bot, ChannelID)
