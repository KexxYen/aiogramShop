from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, FSInputFile, CallbackQuery, InputMediaPhoto
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
import keyboards.inline_keyboards as kb
import keyboards.reply_keyboards as re_kb
from config import *
from filters.is_admin import IsAdmin
import db_handler.requests as rq

import os
from aiofiles import open as aio_open
from uuid import uuid4


AdminPanelRouter = Router()

class AddBalance(StatesGroup):
    wait_id = State()
    wait_sum = State()
    all_right = State()

# Запуск админ панели
@AdminPanelRouter.message(Command("admin"), IsAdmin())
async def show_admin_panel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer_photo(photo=FSInputFile(adm), caption="Админ панель", reply_markup=kb.adm)

@AdminPanelRouter.callback_query(F.data == "admin_panel", IsAdmin())
async def show_admin_panel(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.clear()
    await callback.message.edit_media(media=InputMediaPhoto(media=FSInputFile(adm), caption="Админ панель"), reply_markup=kb.adm)

#Статистика бота
@AdminPanelRouter.callback_query(F.data == "statistic", IsAdmin())
async def show_statistics(callback: CallbackQuery):
    await callback.answer()
    col = await rq.get_col_users()
    new_users = await rq.get_new_users()
    await callback.message.edit_media(
        media=InputMediaPhoto(
            media=FSInputFile(adm),
            caption="\n".join([
                "📊 <b>Статистика:</b>",

                f"👥 Число пользователей: {col}",
                f"🕒 Новых пользователей за 1 час: {new_users['last_1_hour']}",
                f"⏰ Новых пользователей за 6 часов: {new_users['last_6_hours']}",
                f"🕰️ Новых пользователей за 24 часа: {new_users['last_24_hours']}",
                f"📅 Новых пользователей за 7 дней: {new_users['last_7_days']}",
                f"📅 Новых пользователей за 30 дней: {new_users['last_30_days']}",
                
            ]),
            parse_mode="HTML"
        ),
        reply_markup=kb.adm,
    )
#Добавление баланса пользователям
@AdminPanelRouter.callback_query(F.data == "addbalance", IsAdmin())
async def add_balance(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(AddBalance.wait_id)
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(adm), caption="Введите telegram ID пользователя:"),
        reply_markup=kb.inAdminPanel
    )

@AdminPanelRouter.message(AddBalance.wait_id)
async def id_for_add(message: Message, state: FSMContext):
    input = message.text.strip()  # Убираем лишние пробелы

    if input.isdigit() and await rq.is_user(int(input)):
        await state.set_state(AddBalance.wait_sum)
        await state.update_data(tg_id=int(input))
        await message.answer(text=f"Отлично!\nТеперь введите сумму пополнения пользователя с tg ID - <code>{input}</code>",
            parse_mode="HTML"
        )
    else:
        await message.answer(text="Такой tg ID не зарегистрирован в боте, либо проверьте правильно ли вы написали tg ID.",
            reply_markup=kb.inMain
        )

@AdminPanelRouter.message(AddBalance.wait_sum)
async def sum_for_add(message: Message, state: FSMContext):
    input = message.text.strip()

    if input.isdigit() and int(input) > 0:
        await state.set_state(AddBalance.all_right)
        await state.update_data(sum=int(input))
        data = await state.get_data()
        tgID = data.get('tg_id')
        summ = data.get('sum')
        await message.answer_photo(
            photo=FSInputFile(adm),
            caption=(
                f"Вы уверены, что хотите пользователю с tg ID - {tgID} пополнить счёт на {summ}.00 рублей?"
            ),
            reply_markup=kb.adm_add_balance
        )
    else:
        await message.answer("Некорректное значение суммы. Введите положительное число.")

@AdminPanelRouter.callback_query(F.data == "add")
async def add_sum_on_balance(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    data = await state.get_data()
    tgID = data.get('tg_id')
    summ = data.get('sum')
    await state.clear()
    await rq.add_balance(tgID, summ)
    await callback.message.edit_media(InputMediaPhoto(media=FSInputFile(adm), caption="Деньги успешно зачислены."),reply_markup=kb.inAdminPanel)
    await state.clear()


# Добавление/удаление товаров 
class AddProduct(StatesGroup):
    wait_name = State()
    wait_description = State()
    wait_photo = State()
    wait_price = State()

@AdminPanelRouter.callback_query(F.data == "editproduct")
async def edit_product(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(InputMediaPhoto(media=FSInputFile(adm), caption="Выберите действие: "), reply_markup=kb.adm_edit_product)

@AdminPanelRouter.callback_query(F.data == "add_product")
async def add_product(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(InputMediaPhoto(media=FSInputFile(adm), caption="Выберите категорию товара: "), reply_markup= kb.vbucksvsbundles)

@AdminPanelRouter.callback_query(F.data.startswith("addproduct"))
async def add_vbucks(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    _, category = callback.data.split(":")
    await state.update_data(category=category)

    await state.set_state(AddProduct.wait_name)
    await callback.message.edit_media(InputMediaPhoto(media=FSInputFile(adm), caption="Напишите название товара и колбек(Отряд Fortnite-FortniteCrew)"), reply_markup= kb.inAdminPanel)

@AdminPanelRouter.message(AddProduct.wait_name)
async def add_vbucks(message: Message, state: FSMContext):
    input = message.text
    await state.update_data(name=input)

    await state.set_state(AddProduct.wait_description)
    await message.answer(text="Отправьте описание товара", reply_markup=kb.inAdminPanel)

@AdminPanelRouter.message(AddProduct.wait_description)
async def add_vbucks(message: Message, state: FSMContext):
    input = message.text
    await state.update_data(description=input)

    await state.set_state(AddProduct.wait_photo)
    await message.answer(text="Отправьте фото товара", reply_markup=kb.inAdminPanel)

@AdminPanelRouter.message(AddProduct.wait_photo)
async def add_vbucks(message: Message, state: FSMContext):
    if not message.photo:
        await message.answer(text="Пожалуйста, отправьте фото товара.", reply_markup=kb.inAdminPanel)
        return
    
    input = message.photo[-1].file_id
    await state.update_data(image=input)
    
    await state.set_state(AddProduct.wait_price)
    await message.answer(text="Отправьте цену товара", reply_markup=kb.inAdminPanel)

@AdminPanelRouter.message(AddProduct.wait_price)
async def add_vbucks(message: Message, state: FSMContext):
    input = message.text
    if not input.isdigit():
        await message.answer(text="Цена должна быть числом. Попробуйте снова.", reply_markup=kb.inAdminPanel)
        return

    await state.update_data(price=input)

    data = await state.get_data()

    category = data.get('category')
    name = data.get('name')
    description = data.get('description')
    image = data.get('image')
    price = data.get('price')
    
    await message.answer_photo(
    photo=image,
    caption=(
        f"<b>Категория:</b> {category}\n\n"
        f"<b>💎Название:</b> {name}\n"
        f"<b>💰Цена:</b> {price}\n\n"
        f"<b>📃Описание:\n</b> {description}\n"
    )
    , parse_mode="HTML",
    reply_markup=kb.adm_add_or_no
)
    
# @AdminPanelRouter.callback_query("addproduct")
# async def add_vbucks(callback: CallbackQuery, state: FSMContext):

#     data = await state.get_data()

#     category = data.get('category')
#     name = data.get('name')
#     description = data.get('description')
#     image = data.get('image') 
#     price = data.get('price')

#     file_path = f"image/{category}_img"  # Папка для сохранения

#     await add_product(
#         category=category,
#         name=name,
#         description=description,
#         image_url=file_path,  
#         price=price
#     )

#     await callback.message.answer("Продукт успешно добавлен!")