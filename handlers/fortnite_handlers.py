from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, FSInputFile, CallbackQuery, InputMediaPhoto
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
import keyboards.inline_keyboards as kb
import db_handler.requests as rq
from config import *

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
# донат вбакс
@FortRouter.callback_query(F.data == "v-bucks")
async def vbucks(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile("img/vbucks_img/VbucksList.png"), caption="Выберите тип товара"),
        reply_markup= await kb.BulderKeyboards(kb.point, "fortnite", 2)
    )
#донат наборы
@FortRouter.callback_query(F.data == "bundles")
async def vbucks(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile("img/bundles/BundlesList.png"), caption="Выберите тип товара"),
        reply_markup= await kb.BulderKeyboards(kb.bundles, "fortnite", 1)
    )

@FortRouter.callback_query(F.data.in_([item['callback'] for item in kb.point]))
async def handle_vbucks(callback: CallbackQuery, state: FSMContext):
    selected_item = next((item for item in kb.point if item['callback'] == callback.data), None)
    if selected_item:
        image_url =f"img/vbucks_img/{selected_item['callback']}.png"
        await state.update_data(product_name=selected_item['name'],
                                product_price=selected_item.get('price', 'Цена не указана'),
                                image=image_url)
        
        await callback.message.edit_media(
            InputMediaPhoto(
                media=FSInputFile(image_url),
                caption=(
                    f"<b>💎 Товар:</b> {selected_item['name']} \n"
                    f"<b>💰 Стоимость:</b> {selected_item.get('price', 'Цена не указана')} рублей\n\n"
                    f"❗️ Перед совершением покупки, пожалуйста, ознакомьтесь с "
                    f"<b><a href='https://telegra.ph/Instrukciya-po-pokupke-01-05'>инструкцией</a></b>"
                ),
                parse_mode="HTML"
            ),
            reply_markup=kb.productVbucks
        )

@FortRouter.callback_query(F.data.in_([item['callback'] for item in kb.bundles]))
async def handle_bundles(callback: CallbackQuery, state: FSMContext):
    selected_item = next((item for item in kb.bundles if item['callback'] == callback.data), None)
    
    if selected_item:
        image_url =f"img/bundles/{selected_item['callback']}.png"
        await state.update_data(
            product_name=selected_item['name'],
            product_price=selected_item.get('price', 'Цена не указана'),
            image=image_url
        )

        description = selected_item.get('description')
        description_text = f"<b>📃 Описание:</b>\n{description}\n\n" if description else ""

        await callback.message.edit_media(
            InputMediaPhoto(
                media=FSInputFile(image_url),
                caption=(
                    f"<b>💎 Товар:</b> {selected_item['name']} \n"
                    f"<b>💰 Стоимость:</b> {selected_item.get('price', 'Цена не указана')} рублей\n\n"
                    f"{description_text}"
                    f"❗️ Перед совершением покупки, пожалуйста, ознакомьтесь с "
                    f"<b><a href='https://telegra.ph/Instrukciya-po-pokupke-01-05'>инструкцией</a></b>"
                ),
                parse_mode="HTML"
            ),
            reply_markup=kb.productBundles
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
                f"<b>💰 Стоимость:</b> {product_price},00₽ \n\n"
                f"<b>⚠️ Подтвердите покупку</b>"
            ),
            parse_mode="HTML"
        ),reply_markup=kb.buyProduct
    )




@FortRouter.callback_query(F.data == "pay")
async def receive_receipt(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    price = int(data.get('product_price', 0))  # Приведение к числу, если None
    user_id = callback.from_user.id
    balance = await rq.get_balance(user_id)
    await callback.answer()
    if balance is None:
        await callback.message.answer("Ошибка: Баланс пользователя не найден.")
        return
    
    if int(balance) >= price:
        await rq.min_balance(user_id, price)
        product_name = data.get('product_name', 'Неизвестный товар')

        user_contact = (
            f"<b>Покупатель:</b>\n"
            f"Имя: {callback.from_user.first_name or 'Не указано'}\n"
            f"Username: @{callback.from_user.username or 'Не указан'}\n"
            f"ID: {callback.from_user.id}"
        )

        await callback.message.answer(text=(
            f"Спасибо! Ваш заказ в обработке.✅ Мы свяжемся с вами в ближайшее время.\n\n"
            f"<b>❗️ВНИМАНИЕ: С вами свяжется один из администраторов\n </b>"
            f"<b>(@fortbucks_support, @fortbucksSupport). Других администраторов у нас нет❗️</b>"
            ),
            parse_mode="HTML", reply_markup=kb.inMain)

        admins = await rq.get_adminsIDS()
        for admin in admins:
            await callback.message.bot.send_message(
                chat_id=admin,
                text=(
                    f"📄 Новый заказ\n\n"
                    f"<b>Товар:</b> {product_name}\n\n"
                    f"{user_contact}\n\n"
                ),
                parse_mode="HTML"
            )
            await state.clear()
    else:
        await callback.message.answer(text="🛑У вас недостаточно средств для покупки.\n\nПожалуйста, пополните баланс в личном кабинете, чтобы продолжить! 💳✨", reply_markup= kb.notpay)
    
