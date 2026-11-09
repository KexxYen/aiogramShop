import os
from config import bot

async def download_image(image_id, category, file_name):
    file_info = await bot.get_file(image_id)
    file_path = file_info.file_path

    save_dir = f"materials/{category}_img"
    os.makedirs(save_dir, exist_ok=True)
    save_path = f"{save_dir}/{file_name}.png"

    await bot.download_file(file_path, save_path)

    return save_path  

async def delete_image(category, file_name):
    save_dir = f"materials/{category}_img"
    save_path = f"{save_dir}/{file_name}.png"

    if os.path.exists(save_path):
        os.remove(save_path)
        return f"Изображение {file_name}.png успешно удалено."
    else:
        return f"Файл {file_name}.png не найден."
