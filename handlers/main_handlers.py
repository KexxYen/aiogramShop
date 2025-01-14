from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, FSInputFile, CallbackQuery, InputMediaPhoto
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
import keyboards.inline_keyboards as kb
from config import *
from filters.utils import subscription_middleware
import db_handler.requests as rq

MainRouter = Router()

# главное меню
@MainRouter.callback_query(F.data == "check_subscription")
async def check_subscription(callback: CallbackQuery):
    user_id = callback.from_user.id

    if await subscription_middleware.is_subscribed(user_id):
        await callback.message.answer(text="Спасибо за подписку✅", reply_markup=kb.inMain)
        await rq.add_user(callback.from_user.id, callback.from_user.username)
        await callback.answer() 
    else:
        await callback.message.answer(text="Вы всё ещё не подписаны. Подпишитесь и попробуйте снова.", reply_markup=kb.notSubscribed)

@MainRouter.message(CommandStart())
async def cmd_start(message:Message):
    
    await message.answer_photo(photo= FSInputFile(logoPath), caption=f"Добро пожаловать в Fortbucks - лучший магазин Fortnite!", reply_markup= kb.main)

@MainRouter.callback_query(F.data == "back")
async def shop(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await rq.add_user(callback.from_user.id, callback.from_user.username)
    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(logoPath), caption="Добро пожаловать в Fortbucks - лучший магазин Fortnite!"),
        reply_markup=kb.main
    )

# Контакты
@MainRouter.callback_query(F.data == "contacts")
async def contacts (callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(support), caption=f"Контакты"),
        reply_markup=kb.contacts
    )


# список доступных игр
@MainRouter.callback_query(F.data == "shop")
async def shop(callback: CallbackQuery):
    await callback.answer()
    await rq.add_user(callback.from_user.id, callback.from_user.username)
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(logoPath), caption="Выберите игру"),
        reply_markup=kb.shop
    )
