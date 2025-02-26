from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, FSInputFile, CallbackQuery, InputMediaPhoto
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
import keyboards.inline_keyboards as kb
import db_handler.requests_db as rq
from config import *
import os
from datetime import datetime 

FortRouter = Router()

logoPath = "img/logo.png"
tbank = "img/t-bank.jpg"


class PurchaseFSM(StatesGroup):
    select_product = State()
    confirm_purchase = State()
    wait_for_receipt = State()

# донат фортнайт
@FortRouter.callback_query(F.data == "fortnite")
async def fortnite(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile("img/products.png"), caption="Выберите категорию товара"),
        reply_markup=kb.shopFortnite
    )

@FortRouter.callback_query(F.data.startswith("product"))
async def vbucks_or_bundles(callback: CallbackQuery):
    await callback.answer()
    
    _, category = callback.data.split(':')
    prodList = await rq.get_products("category", category)
    columns = 2 if category == "vbucks" else 1
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(f"image/other_img/{category}List.png"), caption="Выберите тип товара"),
        reply_markup=await kb.BulderKeyboards(prodList, "fortnite", "prodcallback", columns)
    )

@FortRouter.callback_query(F.data.startswith("prodcallback"))
async def cardProduct(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    _, product_callback = callback.data.split(":")

    product_list = await rq.get_products("callback", product_callback)
    product = product_list[0]
    
    image_url = product['image_url']
    name = product['name']
    price = product['price']
    description = product.get('description')
    category = product['category']
    
    keyboard = kb.productbundles if category == "bundles" else kb.productvbucks
    description_text = f"📜 <b>Описание:\n</b>{description}\n\n" if description else ""

    await state.update_data(
        product_name=name,
        product_callback=product_callback,
        product_price=price,
        image=image_url
    )
    await callback.message.edit_media(
             InputMediaPhoto(
                 media=FSInputFile(image_url),
                 caption=(
                     f"<b>💎 Товар:</b> {name} \n"
                     f"<b>💰 Стоимость:</b> {int(price)} рублей\n\n"
                     f"{description_text}"
                     f"❗️ Перед совершением покупки, пожалуйста, ознакомьтесь с "
                     f"<b><a href='https://telegra.ph/Instrukciya-po-pokupke-01-05'>инструкцией</a></b>"
                 ),
                 parse_mode="HTML"
             ),
             reply_markup=keyboard
         )


@FortRouter.callback_query(F.data == "buy")
async def vbucks(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    product_name = data.get('product_name', 'Неизвестный товар')
    product_price = data.get('product_price', 'Неизвестная цена')
    image_url = data.get('image', None)

    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(
            media=FSInputFile(image_url),
            caption=(
                f"<b>💎 Товар:</b> {product_name} \n"
                f"<b>💰 Стоимость:</b> {product_price}₽ \n\n"
                f"<b>⚠️ Подтвердите покупку ⚠️</b>"
            ),
            parse_mode="HTML"
        ),reply_markup=kb.buyProduct
    )


@FortRouter.callback_query(F.data == "pay")
async def receive_receipt(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    data = await state.get_data()
    price = int(data.get('product_price', 0))
    user_id = callback.from_user.id
    balance = await rq.get_balance(user_id)

    if balance is None:
        await callback.message.answer("Ошибка: Баланс пользователя не найден.")
        return
    
    if int(balance) >= price:
        await rq.min_balance(user_id, price)

        product_name = data.get('product_name', 'Неизвестный товар')
        product_callback = data.get('product_callback') 

        today_date = datetime.now().strftime("%y%m%d%H%M")
        order_number = f"{user_id}-{today_date}"

        await rq.add_offer(callback.from_user.id, product_callback, order_number)



        await callback.message.answer(text=(
            f"<b>📦 Заказ №{order_number}\n\n</b>"
            f"✅ Ваш заказ в очереди!\n"
            f"Мы свяжемся с вами в ближайшее время.\n\n"
            f"<b>Пожалуйста, обратите внимание</b>, что всё общение проходит через бота!"
            ),
            parse_mode="HTML", reply_markup=kb.inMain)
        
        admins = await rq.get_adminsIDS()
        for admin in admins:
            await callback.message.bot.send_message(
                chat_id=admin,
                text=(  
                    f"<b>🎟️ Новый заказ №{order_number}</b>\n\n"
                    f"<b>Товар: {product_name} — {price}₽</b>\n\n"
                ),
                parse_mode="HTML", reply_markup=kb.adm_order
            )
            await state.clear()
    else:
        await callback.message.answer(text="🛑У вас недостаточно средств для покупки.\n\nПожалуйста, пополните баланс в личном кабинете, чтобы продолжить! 💳✨", reply_markup= kb.notpay)
    
