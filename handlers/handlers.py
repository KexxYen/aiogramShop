from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, FSInputFile, CallbackQuery, InputMediaPhoto
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
import keyboards.keyboards as kb

router = Router()

ADMINS = ["5322613751", "6520663968"]
logoPath = "img/logo.png"
tbank = "img/t-bank.jpg"


class PurchaseFSM(StatesGroup):
    select_product = State()
    confirm_purchase = State()
    wait_for_receipt = State()

# главное меню
@router.message(CommandStart())
async def cmd_start(message:Message):
    await message.answer_photo(photo= FSInputFile(logoPath), caption=f"Добро пожаловать в Fortbucks - лучший магазин Fortnite!", reply_markup= kb.main)

@router.callback_query(F.data == "back")
async def shop(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(logoPath), caption="Добро пожаловать в Fortbucks - лучший магазин Fortnite!"),
        reply_markup=kb.main
    )

#профиль
@router.callback_query(F.data == "profile")
async def shop(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(logoPath), caption=f"Это ваш личный кабинет, {callback.from_user.first_name}!\nВаш ID: {callback.from_user.id}"),
        reply_markup=kb.profile
    )

@router.callback_query(F.data == "contacts")
async def shop(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(logoPath), caption=f"Контакты"),
        reply_markup=kb.contacts
    )
# список доступных игр
@router.callback_query(F.data == "shop")
async def shop(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(logoPath), caption="Выберите игру"),
        reply_markup=kb.shop
    )

# донат фортнайт
@router.callback_query(F.data == "fortnite")
async def fortnite(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(logoPath), caption="Выберите категорию товара"),
        reply_markup=kb.shopFortnite
    )
# донат вбакс
@router.callback_query(F.data == "v-bucks")
async def vbucks(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(logoPath), caption="Выберите тип товара"),
        reply_markup= await kb.BulderKeyboards(kb.point)
    )
#донат наборы
@router.callback_query(F.data == "bundles")
async def vbucks(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(logoPath), caption="Выберите тип товара"),
        reply_markup= await kb.BulderKeyboards(kb.bundles)
    )

@router.callback_query(F.data.in_([item['callback'] for item in kb.point]))
async def handle_vbucks(callback: CallbackQuery, state: FSMContext):
    selected_item = next((item for item in kb.point if item['callback'] == callback.data), None)
    if selected_item:
        await state.update_data(product_name=selected_item['name'], product_price=selected_item.get('price', 'Цена не указана'))
        
        await callback.message.edit_media(
            InputMediaPhoto(
                media=FSInputFile(logoPath),
                caption=(
                    f"<b>Товар:</b> {selected_item['name']} \n"
                    f"<b>Стоимость:</b> {selected_item.get('price', 'Цена не указана')} рублей\n\n"
                    f"❗️ Перед совершением покупки, пожалуйста, ознакомьтесь с "
                    f"<b><a href='https://telegra.ph/Instrukciya-po-pokupke-01-05'>инструкцией</a></b>"
                ),
                parse_mode="HTML"
            ),
            reply_markup=kb.product
        )

@router.callback_query(F.data.in_([item['callback'] for item in kb.bundles]))
async def handle_bundles(callback: CallbackQuery, state: FSMContext):
    selected_item = next((item for item in kb.bundles if item['callback'] == callback.data), None)
    if selected_item:
        # Сохраняем выбранный набор в состояние FSM
        await state.update_data(product_name=selected_item['name'], product_price=selected_item.get('price', 'Цена не указана'))
        
        await callback.message.edit_media(
            InputMediaPhoto(
                media=FSInputFile(logoPath),
                caption=(
                    f"<b>Товар:</b> {selected_item['name']} \n"
                    f"<b>Стоимость:</b> {selected_item.get('price', 'Цена не указана')} рублей\n\n"
                    f"❗️ Перед совершением покупки, пожалуйста, ознакомьтесь с "
                    f"<b><a href='https://telegra.ph/Instrukciya-po-pokupke-01-05'>инструкцией</a></b>"
                ),
                parse_mode="HTML"
            ),
            reply_markup=kb.product
        )


@router.callback_query(F.data == "buy")
async def vbucks(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    product_name = data.get('product_name', 'Неизвестный товар')
    product_price = data.get('product_price', 'Неизвестная цена')

    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(
            media=FSInputFile(tbank),
            caption=(
                f"<b>💳 Оплата заказа на Т-БАНК</b>\n"
                f"<b>Товар:</b> {product_name} \n"
                f"<b>Стоимость:</b> {product_price},00₽ \n"
                f"Номер карты: 2200 7004 3442 2043 \n\n"
                f"В КОММЕНТАРИИ К ПЕРЕВОДУ НИЧЕГО НЕ УКАЗЫВАЙТЕ\n\n"
                f"❗️После оплаты отправьте чек сюда❗️"
            ),
            parse_mode="HTML"
        ),
    )
    await state.set_state(PurchaseFSM.wait_for_receipt)



@router.message(PurchaseFSM.wait_for_receipt)
async def receive_receipt(message: Message, state: FSMContext):
    if not message.document:
        await message.answer("Пожалуйста, отправьте чек в формате PDF.")
        return

    data = await state.get_data()
    product_name = data.get('product_name', 'Неизвестный товар')

    user_contact = (
        f"<b>Покупатель:</b>\n"
        f"Имя: {message.from_user.first_name or 'Не указано'}\n"
        f"Username: @{message.from_user.username or 'Не указан'}\n"
        f"ID: {message.from_user.id}"
    )

    await message.answer(text=(
        f"Спасибо! Ваш заказ в обработке.✅ Мы свяжемся с вами в ближайшее время.\n\n"
        f"<b>❗️ВНИМАНИЕ: С вами свяжется один из администраторов\n </b>"
        f"<b>(@Anonzzzz, @rainyeve). Других администраторов у нас нет❗️</b>"
        ),
          parse_mode= "HTML",reply_markup= kb.buyDone)

    for admin in ADMINS:
        await message.bot.send_message(
            chat_id=admin,
            text=(
                f"📄 Новый заказ\n\n"
                f"<b>Товар:</b> {product_name}\n\n"
                f"{user_contact}\n\n"
                f"<b>Чек:</b> отправлен ниже."
            ),
            parse_mode="HTML"
        )
        await message.bot.send_document(chat_id=admin, document=message.document.file_id)
    await state.clear()
