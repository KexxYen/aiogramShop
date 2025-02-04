from aiogram import Bot, Dispatcher
import os
from dotenv import load_dotenv
from middlewares.main_middlewares import SubscriptionMiddleware
from config import *

load_dotenv()
tokenBot = os.getenv('TOKEN')

bot = Bot(token=tokenBot)
dp = Dispatcher()

subscription_middleware = SubscriptionMiddleware(bot, ChannelID)

async def download_image(image_id, category, file_name):
    file_info = await bot.get_file(image_id)
    file_path = file_info.file_path

    save_dir = f"image/{category}_img"
    save_path = f"{save_dir}/{file_name}.png"

    # Скачиваем изображение
    await bot.download_file(file_path, save_path)

    return save_path  # Возвращаем путь к сохранённому файлу

async def delete_image(category, file_name):
    save_dir = f"image/{category}_img"
    save_path = f"{save_dir}/{file_name}.png"

    if os.path.exists(save_path):
        os.remove(save_path)
        return f"Изображение {file_name}.png успешно удалено."
    else:
        return f"Файл {file_name}.png не найден."