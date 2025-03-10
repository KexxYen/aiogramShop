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

class VbucksPresent(StatesGroup):
    wait_vbucks_amount = State()
# донат фортнайт
@FortRouter.callback_query(F.data == "fortnite")
async def fortnite(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile("img/products.png"), caption="Выберите категорию товара"),
        reply_markup=kb.shopFortnite
    )

@FortRouter.callback_query(F.data == "presentsvbucks")
async def vbucks_or_bundles(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(vbucks_present), caption=(f"⚠️ Перед оформлением заказа убедитесь, что добавили все наши игровые профили в друзья.\n\n"
                                                               f"📌 Список аккаунтов для добавления: FBUCKS2, FORTBUCKS3, FBUCKS4, FORTBUCKS5\n\n"
                                                               f"🎁 Доставка подарков осуществляется через систему друзей в Fortnite спустя 48 часов после добавления в друзья\n\n"
                                                               f"❗️ Учтите: В-баксы не начисляются на ваш баланс — вы получите выбранные предметы из магазина Fortnite.")), reply_markup= kb.shop_vbucks_presents)

@FortRouter.callback_query(F.data == "amountvucks")
async def vbucks_or_bundles(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(VbucksPresent.wait_vbucks_amount)
    await callback.message.answer(
        text="Пожалуйста, напишите количество В-баксов:\nОт 100 до 5000 (с шагом в 100 В-баксов).",
        reply_markup=kb.inMain
    )

@FortRouter.message(VbucksPresent.wait_vbucks_amount)
async def process_vbucks_amount(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Введите число от 100 до 5000, кратное 100.")
        return

    amount = int(message.text)
    
    if 100 <= amount <= 5000 and amount % 100 == 0:

        price = amount / 100 * int(VBUCKS_WELL)
        name = f"{amount} В-баксов (подарок)"
        callback = f"VbucksPresent{amount}"

        print(price)

        await state.update_data(
            product_name=name,
            product_callback=callback,
            product_price=price
            )
        
        await message.answer_photo(
            photo=FSInputFile(vbucks_present),
            caption=(
                f"<b>💎 Товар:</b> {name} \n"
                f"<b>💰 Стоимость:</b> {int(price)} рублей\n\n"
                f"❗️ Перед совершением покупки, пожалуйста, ознакомьтесь с "
                f"<b><a href='https://telegra.ph/Instrukciya-po-pokupke-01-05'>инструкцией</a></b>"
            ),
            parse_mode="HTML",
            reply_markup=kb.buyProduct
        )
        
    else:
        await message.answer("Введите корректное число от 100 до 5000, кратное 100.", reply_markup= kb.inMain)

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
    price = int(data.get('product_price'))
    product_name = data.get('product_name')
    product_callback = data.get('product_callback') 
    user_id = callback.from_user.id
    balance = await rq.get_balance(user_id)

    if not all([price, product_name, product_callback]):
        await callback.message.answer(text="Ошибка, попробуйте заново!", reply_markup=kb.inMain)
        return
    
    if int(balance) >= price:
        await rq.min_balance(user_id, price)

        today_date = datetime.now().strftime("%y%m%d%H%M%S")
        order_number = f"{user_id}-{today_date}"

        await rq.add_offer(callback.from_user.id, product_callback, order_number)

        await callback.message.answer(text=(
            f"<b>📦 Заказ №{order_number}\n\n</b>"
            f"✅ Ваш заказ в очереди!\n"
            f"Мы свяжемся с вами в ближайшее время.\n\n"
            f"⚠️ <b>Пожалуйста, обратите внимание</b>, что всё общение проходит через бота!"
            ),
            parse_mode="HTML", reply_markup=kb.inMain)
        
        admins = await rq.get_adminsIDS()
        for admin in admins:
            await callback.message.bot.send_message(
                chat_id=admin,
                text=(  
                    f"<b>📦 Новый заказ №{order_number}</b>\n\n"
                    f"<b>Товар: {product_name} — {price}₽</b>\n\n"
                ),
                parse_mode="HTML", reply_markup=kb.adm_order
            )
            await state.clear()
    else:
        await callback.message.answer(text="🛑У вас недостаточно средств для покупки.\n\nПожалуйста, пополните баланс в личном кабинете, чтобы продолжить! 💳✨", reply_markup= kb.notpay)
    
