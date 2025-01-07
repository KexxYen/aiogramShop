from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, FSInputFile, CallbackQuery, InputMediaPhoto
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
import keyboards.keyboards as kb
from config import *
from filters.is_admin import IsAdmin
import db_handler.requests as rq

AdminPanelRouter = Router()
adm = "img/adminLogo.png"

@AdminPanelRouter.message(F.text == "adm", IsAdmin())
async def show_admin_panel(message: Message):
    await message.answer_photo(photo=FSInputFile(adm), caption="Админ панель", reply_markup=kb.adm)

@AdminPanelRouter.callback_query(F.data == "statistic", IsAdmin())
async def show_statistics(callback: CallbackQuery):
    await callback.answer()
    col = await rq.get_col_users()  # Вызываем с await
    formatted_users = "\n\n".join(await rq.get_all_users())
    await callback.message.edit_media(
        media=InputMediaPhoto(media=FSInputFile(adm), caption=(
            f"Статистика:\n"
            f"Число пользователей: {col}\n\n"
            f"Пользователи:<code>\n{formatted_users}</code>"
        ),parse_mode="HTML"),
        reply_markup=kb.adm,
    )