from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, FSInputFile, CallbackQuery, InputMediaPhoto
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
import keyboards.inline_keyboards as kb
import keyboards.reply_keyboards as rkb
from config import adm, bot, GREETING_MESSAGE, EMAIL_CODE_LOGIN, EMAIL_CODE_REGION_CHANGE, FAREWELL_MESSAGE, VBUCKS_WELL
from filters.is_admin import IsAdmin
import db_handler.requests_db as rq
import filters.utils as ut


AdminPanelRouter = Router()


"""Запуск админ панели"""
@AdminPanelRouter.message(Command("admin"), IsAdmin())
async def show_admin_panel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer_photo(photo=FSInputFile(adm), caption="Админ панель", reply_markup=kb.adm)

@AdminPanelRouter.callback_query(F.data == "admin_panel", IsAdmin())
async def show_admin_panel(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.clear()
    await callback.message.edit_media(media=InputMediaPhoto(media=FSInputFile(adm), caption="Админ панель"), reply_markup=kb.adm)





"""Статистика бота"""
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

                f"👥 Число пользователей: {col}\n",
                f"🕒 Новых пользователей за 1 час: {new_users['last_1_hour']}",
                f"⏰ Новых пользователей за 6 часов: {new_users['last_6_hours']}",
                f"🕰️ Новых пользователей за 24 часа: {new_users['last_24_hours']}",
                f"🕰️ Новых пользователей за 3 дня: {new_users['last_3_days']}",
                f"📅 Новых пользователей за 7 дней: {new_users['last_7_days']}",
                f"📅 Новых пользователей за 30 дней: {new_users['last_30_days']}",
                
            ]),
            parse_mode="HTML"
        ),
        reply_markup=kb.adm,
    )





"""Добавление баланса пользователям"""
class AddBalance(StatesGroup):
    wait_id = State()
    wait_sum = State()
    all_right = State()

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

@AdminPanelRouter.callback_query(F.data == "add", IsAdmin())
async def add_sum_on_balance(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    data = await state.get_data()
    tgID = data.get('tg_id')
    summ = data.get('sum')
    print(type(summ))
    await state.clear()
    await rq.add_balance(tgID, summ)
    await callback.message.edit_media(InputMediaPhoto(media=FSInputFile(adm), caption="Деньги успешно зачислены."),reply_markup=kb.inAdminPanel)
    await state.clear()





"""Добавление/удаление товаров"""
class AddProduct(StatesGroup):
    wait_name = State()
    wait_description = State()
    wait_photo = State()
    wait_price = State()

@AdminPanelRouter.callback_query(F.data == "editproduct", IsAdmin())
async def edit_product(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(InputMediaPhoto(media=FSInputFile(adm), caption="Выберите действие: "), reply_markup=kb.adm_edit_product)

@AdminPanelRouter.callback_query(F.data == "add_product", IsAdmin())
async def add_product(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(InputMediaPhoto(media=FSInputFile(adm), caption="Выберите категорию товара: "), reply_markup= kb.vbucksvsbundles)

@AdminPanelRouter.callback_query(F.data.startswith("addproduct"), IsAdmin())
async def add_vbucks(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    _, category = callback.data.split(":")
    await state.update_data(category=category)

    await state.set_state(AddProduct.wait_name)
    await callback.message.edit_media(InputMediaPhoto(media=FSInputFile(adm), caption="Напишите название товара и колбек(Отряд Fortnite:FortniteCrew или 1000 В-баксов:1000VBucks)"), reply_markup= kb.inAdminPanel)

@AdminPanelRouter.message(AddProduct.wait_name)
async def add_vbucks(message: Message, state: FSMContext):
    name, callback = message.text.split(":")
    await state.update_data(name=name, callback=callback)

    await state.set_state(AddProduct.wait_description)
    await message.answer(text="Отправьте описание товара(если его нет отравьте «-»')", reply_markup=kb.inAdminPanel)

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
    await state.update_data(image_id=input)
    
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
    product_callback = data.get('callback')
    description = data.get('description')
    image_id = data.get('image_id')
    price = data.get('price')
    
    await message.answer_photo(
    photo=image_id,
    caption=(
        f"<b>Категория:</b> {category}\n\n"
        f"<b>💎Название:</b> {name}\n"
        f"<b>🔙Колбек:</b> {product_callback}\n"
        f"<b>💰Цена:</b> {price}\n\n"
        f"<b>📃Описание:\n</b> {description}\n"
    )
    , parse_mode="HTML",
    reply_markup=kb.adm_add_or_no
)
    
@AdminPanelRouter.callback_query(F.data == "addProduct", IsAdmin())
async def add_vbucks(callback: CallbackQuery, state: FSMContext):

    data = await state.get_data()

    category = data.get('category')
    name = data.get('name')
    product_callback = data.get('callback')
    description = data.get('description')
    image_id = data.get('image_id') 
    price = data.get('price')

    file_path = await ut.download_image(image_id, category, product_callback)
    if description == "-":
        description = None

    await rq.add_product(
        category=category,
        name=name,
        callback=product_callback,
        description=description,
        image_url=file_path,  
        price=price
    )
    await callback.answer()
    await callback.message.answer("Продукт успешно добавлен!", reply_markup=kb.inAdminPanel)
    await state.clear()





"""Удаление продуктов"""
@AdminPanelRouter.callback_query(F.data == "delete_product", IsAdmin())
async def delete_product(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(adm), caption=f"Выберите категорию товара для удаления:"), 
        reply_markup=kb.deletecategory
    )

@AdminPanelRouter.callback_query(F.data.startswith("deleteproduct"), IsAdmin())
async def delete_product(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    _, category = callback.data.split(":")

    product_list = await rq.get_products("category", category)
    await state.update_data(category=category)

    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(adm), caption=f"Выберите товар для удаления:"), 
        reply_markup=await kb.BulderKeyboards(product_list, "delete_product", "delcallback", 1)
    )

@AdminPanelRouter.callback_query(F.data.startswith("delcallback"), IsAdmin())
async def delete_product(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    _, product_callback = callback.data.split(":")

    product_list = await rq.get_products("callback", product_callback)
    product = product_list[0]
    image_url = product['image_url']

    await state.update_data(product_callback=product_callback)

    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(image_url), caption=(
            f"Название: {product['name']}\n"
            f"Цена: {product['price']}"
            )),
        reply_markup= kb.delete
        )

@AdminPanelRouter.callback_query(F.data == "readyfordel", IsAdmin())
async def delete_product(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    data = await state.get_data()
    
    product_callback = data.get("product_callback")
    category = data.get("category")

    if not product_callback:
        await callback.message.answer("Ошибка: Не удалось получить данные о продукте.")
        return
    
    await rq.delete_products("callback", product_callback)
    result = await ut.delete_image(category, product_callback)
    print(result)
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(adm), caption="Товар успешно удалён"),
        reply_markup=kb.inAdminPanel
    )
    await state.clear()





"""Изменение листов товаров"""
class ListReplace(StatesGroup):
    wait_photo = State()

@AdminPanelRouter.callback_query(F.data == "editlist", IsAdmin())
async def edit_list(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(adm), caption="Выберите категорию, лист которой хотите поменять:"),
        reply_markup=kb.replacecategory
    )

@AdminPanelRouter.callback_query(F.data.startswith("listreplace"), IsAdmin())
async def replace_list_image(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    _, list_callback = callback.data.split(":")

    await state.set_state(ListReplace.wait_photo)
    await state.update_data(list_callback=list_callback)
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(f"image/other_img/{list_callback}List.png"), caption="Отправьте новое изображение:"),
        reply_markup=kb.inAdminPanel
    )

@AdminPanelRouter.message(ListReplace.wait_photo)
async def process_new_image(message: Message, state: FSMContext):
    if not message.photo:
        await message.answer(text="Пожалуйста, отправьте фото товара.", reply_markup=kb.inAdminPanel)
        return

    image_file_id = message.photo[-1].file_id
    await state.update_data(image_url=image_file_id)
    await message.answer_photo(photo=image_file_id, caption="Подтвердите замену изображения:", reply_markup=kb.replaceready)

@AdminPanelRouter.callback_query(F.data == "replaceready", IsAdmin())
async def confirm_image_replacement(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    image_file_id = data.get("image_url")
    list_callback = data.get("list_callback")

    # Удаление старого изображения и сохранение нового
    await ut.delete_image("other", f"{list_callback}List")
    await ut.download_image(image_file_id, "other", f"{list_callback}List")

    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(f"image/other_img/{list_callback}List.png"), caption="✅ Изображение успешно заменено ✅"),
        reply_markup=kb.inAdminPanel
    )
    await state.clear()




"""Заказы"""
@AdminPanelRouter.callback_query(F.data == "orderspending", IsAdmin())
async def get_offers_pending(callback: CallbackQuery):
    offers = await rq.get_offers_pending()
    
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(adm), caption="Заказы в очереди: "),
        reply_markup= await kb.OffersBuilderKeyboards(offers, "admin_panel", "offer_num",  1)
    )

@AdminPanelRouter.callback_query(F.data.startswith("offer_num"), IsAdmin())
async def get_offers_pending(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    _, offer_num = callback.data.split(":")

    offer = await rq.get_offer_data(offer_num)
    offer_user_id = offer["tg_id"]
    if offer["product_callback"].startswith("VbucksPresent"):
        
        price = int(offer["product_callback"][len("VbucksPresent"):]) / 100 * VBUCKS_WELL
        name = f"Вбаксы подарком {offer["product_callback"][len("VbucksPresent"):]}"
    else:
        products = await rq.get_products("callback", offer["product_callback"])
        product = products[0]
        name = product['name']
        price = product['price']

    users = await rq.get_user("tg_id", offer_user_id)
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(adm), caption=(
                                f"<b>Заказ №{offer_num}</b> \n\n"
                                f"<b>Покупатель:</b> @{users['tg_username']} (id: {offer_user_id})\n"
                                f"<b>Товар:</b> {name} — {price}₽\n\n"
                                f"<b>Нажмите «Начать чат», чтобы начать выполнение</b>"

                                    ), parse_mode= "HTML"
        ),
        reply_markup= kb.start_offer
    )

    await state.update_data(user_id=offer_user_id, offer_num=offer_num)


@AdminPanelRouter.callback_query(F.data == "start_chat", IsAdmin())
async def start_chat(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    offer_user_id = data.get("user_id")
    offer_num = data.get("offer_num")
    existing_session = await rq.check_chat_session(offer_num)
    if existing_session:
        await callback.answer("Чат с этим заказом уже активирован!", show_alert=True)
        return
    
    await rq.save_chat_session(admin_id=callback.from_user.id, user_id=offer_user_id, order_num=offer_num)
    await bot.send_message(offer_user_id, f"Заказ №{offer_num} готов к выполнению. К вам подкючился администратор, вы можете общаться.")
    await callback.message.answer("Чат с покупателем активирован!", reply_markup=rkb.offer)

@AdminPanelRouter.message()
async def forward_messages(message: Message):
    chat_session = await rq.get_chat_session(user_id=message.from_user.id)

    # Обработка завершения заказа
    if message.text == "✅ Завершить заказ":
        if chat_session:
            await rq.delete_order(chat_session)
            await rq.update_offer_status(chat_session.order_number, "completed", chat_session.admin_id)
            await bot.send_message(chat_session.admin_id, "✅ Заказ завершён! Чат закрыт.", reply_markup= kb.inAdminPanel)
            await bot.send_message(chat_session.user_id, "✅ Ваш заказ выполнен! Чат закрыт.", reply_markup= kb.inMain)
        else:
            await bot.send_message(message.from_user.id, "❌ Ошибка: Нет активного чата для завершения заказа.")

    # Обработка отложения заказа
    elif message.text == "⏳ Отложить заказ!":
        if chat_session:
            await rq.delete_order(chat_session)
            await bot.send_message(chat_session.admin_id, "⏳ Заказ отложен! Чат сохранён, но заказ в ожидании.", reply_markup=kb.inMain)
            await bot.send_message(chat_session.user_id, "<b>⏳ Ваш заказ временно отложен из-за долгого ожидания ответа.</b>\n\nКак только будете готовы продолжить, пожалуйста, перейдите в профиль и нажмите «Готов к выполнению».", reply_markup=kb.profile, parse_mode="HTML")
        else:
            await bot.send_message(message.from_user.id, "❌ Ошибка: Нет активного чата для отложения заказа.")

    # Обработка отмены заказа
    elif message.text == "❌ Отменить заказ!":
        if chat_session:
            await rq.delete_order(chat_session)
            await rq.update_offer_status(chat_session.order_number, "failed", chat_session.admin_id)
            await bot.send_message(chat_session.admin_id, "❌ Заказ отменён! Чат закрыт.", reply_markup= kb.inAdminPanel)

            offer = await rq.get_offer_data(chat_session.order_number)

            products = await rq.get_products("callback", offer['product_callback'])
            product = products[0]
            await rq.add_balance(chat_session.user_id, product["price"])
            await bot.send_message(chat_session.user_id, "❌ Ваш заказ был отменён, деньги были возвращены на ваш баланс в боте.\n\nЕсли у вас возникают какие-либо вопросы, пожалуйста, обратитесь в поддержку.", reply_markup= kb.inMain)
        else:
            await bot.send_message(message.from_user.id, "❌ Ошибка: Нет активного чата для отмены заказа.")
    
    #Обработка шаблонов для администратора
    elif message.text == "☁️Приветствие" and chat_session.admin_id == message.from_user.id:
        if chat_session:
            if message.from_user.id == chat_session.admin_id:
                await bot.send_message(chat_session.user_id, f"<b>🧑‍💻 Администратор:</b>\n\n{GREETING_MESSAGE}", parse_mode="HTML")
                await bot.send_message(chat_session.admin_id, f"{GREETING_MESSAGE}", parse_mode="HTML")
    
    elif message.text == "☁️Код с почты (логин)" and chat_session.admin_id == message.from_user.id:
        if chat_session:
            if message.from_user.id == chat_session.admin_id:
                await bot.send_message(chat_session.user_id, f"<b>🧑‍💻 Администратор:</b>\n\n{EMAIL_CODE_LOGIN}", parse_mode="HTML")
                await bot.send_message(chat_session.admin_id, f"{EMAIL_CODE_LOGIN}", parse_mode="HTML")

    elif message.text == "☁️Код с почты (смена региона)" and chat_session.admin_id == message.from_user.id:
        if chat_session:
            if message.from_user.id == chat_session.admin_id:
                await bot.send_message(chat_session.user_id, f"<b>🧑‍💻 Администратор:</b>\n\n{EMAIL_CODE_REGION_CHANGE}", parse_mode="HTML")
                await bot.send_message(chat_session.admin_id, f"{EMAIL_CODE_REGION_CHANGE}", parse_mode="HTML")
    
    elif message.text == "☁️Прощание + отзыв" and chat_session.admin_id == message.from_user.id:
        if chat_session:
            if message.from_user.id == chat_session.admin_id:
                await bot.send_message(chat_session.user_id, f"<b>🧑‍💻 Администратор:</b>\n\n{FAREWELL_MESSAGE}", parse_mode="HTML")
                await bot.send_message(chat_session.admin_id, f"{FAREWELL_MESSAGE}", parse_mode="HTML")

    # Перессылка сообщений
    else:
        if chat_session:
            if message.from_user.id == chat_session.user_id:
                if message.photo:
                    await bot.send_photo(chat_session.admin_id, message.photo[-1].file_id, caption=f"🛍 Покупатель:\n{message.caption or ''}</b>", reply_markup=rkb.offer, parse_mode="HTML")
                elif message.sticker:
                    await bot.send_sticker(chat_session.admin_id, message.sticker.file_id)
                else:
                    await bot.send_message(chat_session.admin_id, f"<b>🛍 Покупатель {message.from_user.first_name}:</b>\n\n{message.text}", reply_markup=rkb.offer, parse_mode="HTML")

            elif message.from_user.id == chat_session.admin_id:
                if message.photo:
                    await bot.send_photo(chat_session.user_id, message.photo[-1].file_id, caption=f"<b>🧑‍💻 Администратор:</b>\n{message.caption or ''}")
                elif message.sticker:
                    await bot.send_sticker(chat_session.user_id, message.sticker.file_id)
                else:
                    await bot.send_message(chat_session.user_id, f"<b>🧑‍💻 Администратор:</b>\n\n{message.text}", parse_mode="HTML")

