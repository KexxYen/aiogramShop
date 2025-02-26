from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, FSInputFile, CallbackQuery, InputMediaPhoto
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
import keyboards.inline_keyboards as kb
import config as cfg
import db_handler.requests_db as rq
import random
import httpx
from fastapi import FastAPI, Request, Form

PAYPALYCH_API_KEY = "REDACTED_PROVIDER_KEY"
SHOP_ID = "REDACTED"

ProfileRouter = Router()

class Balance(StatesGroup):
    wait_sum = State()
    payment_done = State()
    wait_receipt = State()

@ProfileRouter.callback_query(F.data == "profile")
async def profile(callback: CallbackQuery):
    await callback.answer()
    balance = await rq.get_balance(callback.from_user.id)
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(cfg.profile), caption = (
                                            f"👋 Добро пожаловать в ваш личный кабинет, {callback.from_user.first_name}!\n\n"
                                            f"🆔 <b>Ваш ID:</b> <code>{callback.from_user.id}</code>\n"
                                            f"💰 <b>Ваш баланс:</b> {balance} ₽\n"), 
                                            parse_mode="HTML"),
                                            reply_markup=kb.profile
    )

@ProfileRouter.callback_query(F.data == "balance")
async def profile(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await state.update_data(user_id=callback.from_user.id)
    await state.set_state(Balance.wait_sum)

    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(cfg.balance), caption=f"Напишите сумму пополнения (10₽ - 20.000₽):"),
        reply_markup=kb.inMain)
    
@ProfileRouter.message(Balance.wait_sum)
async def profile(message: Message, state: FSMContext):
    amount = message.text

    user_id = message.from_user.id

    payment = await create_payment(user_id, amount)

    if amount.isdigit() and 10 < int(amount) < 20000 :

        payment_methods =  InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="💸 СБП", url=payment["payment_url"])],
            [InlineKeyboardButton(text="💸 Переводом на карту", callback_data="transfer_to_card")],
            [InlineKeyboardButton(text= "🔙 Назад", callback_data= "back")]         
            ])

        await message.answer_photo(photo=FSInputFile(cfg.balance), caption=f"Счет на {amount} рублей создан, выберите удобный вам способ оплаты!", reply_markup=payment_methods)

# 📌 Функция для создания платежа
async def create_payment(user_id, amount):
    url = "https://pal24.pro/api/v1/bill/create"
    headers = {"Authorization": f"Bearer {PAYPALYCH_API_KEY}"}
    data = {
        "amount": amount,
        "order_id": f"order_{user_id}_{amount}",  # Уникальный ID заказа
        "description": f"Пополнение баланса для {user_id}",
        "type": "normal",
        "shop_id": SHOP_ID,
        "currency_in": "RUB",
        "custom": str(user_id),
        "payer_pays_commission": 1,
        "name": "Пополнение баланса",
        "ttl": 300
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, headers=headers, data=data)
        result = response.json()

    print(f"🔍 Ответ от API Paypalych: {result}")

    if result.get("success") == "true":
        return {
            "bill_id": result.get("bill_id"),
            "payment_url": result.get("link_page_url", result.get("link_url"))
        }
    return None  # Ошибка

app = FastAPI()


@app.post("/postback")
async def postback_handler(
    Status: str = Form(...),      # Статус платежа (SUCCESS / FAIL)
    InvId: str = Form(...),       # ID заказа
    OutSum: str = Form(...),      # Сумма платежа
    custom: str = Form(...),      # ID пользователя (мы передавали в custom)
):
    """Обработчик postback от Paypalych"""

    # Проверяем статус платежа
    if Status == "SUCCESS":
        # 🟢 Оплата успешна — обновляем баланс пользователя
        await rq.add_balance(int(custom), float(OutSum))

        # 📩 Отправляем уведомление пользователю в Telegram
        cfg.bot.send_message(chat_id=int(custom), text=f"✅ Ваш баланс пополнен на {OutSum}₽!")

        return {"message": "OK"}
    
    else:
        # 🔴 Оплата не прошла
        logging.warning(f"❌ Платёж {InvId} на сумму {OutSum}₽ не выполнен.")
        return {"message": "Payment Failed"}






# async def profile(message: Message, state: FSMContext):
#     amount = message.text
#     if amount.isdigit() and 10 < int(amount) < 20000 :
#         card = random.choice(cfg.payment)

#         await state.update_data(user_id=message.from_user.id, sum=amount, bank=card['bank'])
#         await state.set_state(Balance.payment_done)

#         await message.answer_photo(
#         photo=FSInputFile(cfg.balance),
#         caption=(
#             f"✨ <b>Переведите {amount} рублей на карту: ✨</b>\n\n"
#             f"💳 <b>Номер карты:</b> <code>{card['card']}</code>\n"
#             f"👤 <b>Получатель:</b> {card['card_name']}\n"
#             f"🏦 <b>Банк:</b> {card['bank']}\n\n"
#             f"❗️ <b>Важно: В комментарии к переводу ничего не пишите.</b>\n\n"
#             f"✅ <b>После оплаты нажмите кнопку «Я отправил перевод».</b>"
#         ),
#     parse_mode="HTML",
#     reply_markup=kb.paymentDone
# )
#     else:
#         await message.answer(
#             text="<b>❗Сообщение должно содержать только положительные цифры и сумма должна быть от 10₽ до 20 000₽❗</b>",
#             reply_markup=kb.inMain, parse_mode= "HTML"
#         )


# @ProfileRouter.callback_query(F.data == "paymentDone")
# async def paymentDone(callback: CallbackQuery, state: FSMContext):
#     await state.set_state(Balance.wait_receipt)
#     await callback.message.edit_media(
#         InputMediaPhoto(
#             media=FSInputFile(cfg.balance),
#             caption=(
#                 "📄 Пожалуйста, отправьте в бота <u>чек об оплате</u> в формате файла (PDF) для подтверждения перевода.\n\n"
#                 "❌ <b>Обратите внимание: отправка скриншотов не принимается!</b>\n\n"
#                 "<a href='https://telegra.ph/Kak-otpravit-chek-ob-oplate-02-21'>Как отправить чек в формате PDF?</a>"
#             ),
#             parse_mode="HTML"
#         ),
#         reply_markup=kb.inMain
#     )



# @ProfileRouter.message(Balance.wait_receipt)
# async def profile(message: Message, state: FSMContext):
#     if not message.document:
#         await message.answer(
#             text=("Пожалуйста, отправьте чек в формате PDF.\n\n"
#                   "<a href='https://telegra.ph/Kak-otpravit-chek-ob-oplate-02-21'>Как отправить чек в формате PDF?</a>"), 
#             reply_markup=kb.inMain, parse_mode="HTML"
#         )
#         return

#     data = await state.get_data()
#     user_id = data.get('user_id')
#     amount = data.get('sum')
#     bank = data.get('bank')
#     user_username = message.from_user.username or 'Не указан'
#     admins = await rq.get_adminsIDS()
#     payment_id = await rq.add_payment(tg_id=int(user_id), amount=float(amount), recipient_bank=bank)

#     await message.answer(
#         text=(
#             "<b>✅ Отлично! Твоя заявка на пополнение баланса отправлена администраторам.</b>\n"
#             "Как только администратор подтвердит перевод, средства будут зачислены на ваш баланс!💰\n\n"
#             "🕒 Время работы — <b>11:00 - 00:00 МСК</b>"
#         ), parse_mode= "HTML", reply_markup= kb.inMain
#     )

#     file_id = message.document.file_id

#     for admin in admins:
#         print(admin)
#         keyboard = InlineKeyboardMarkup(inline_keyboard=[
#             [InlineKeyboardButton(text="Перевод пришел", callback_data=f"confirm_payment:{user_id}:{amount}:{payment_id}")],
#             [InlineKeyboardButton(text="Перевод не пришел", callback_data=f"reject_payment:{user_id}:{amount}:{payment_id}")]
#         ])

#         sent_message = await message.bot.send_document(
#             chat_id=admin,
#             document=file_id,
#             caption=(
#                 f"<b>💰 Новый запрос на пополнение баланса:</b>\n\n"
#                 f"<b>Пользователь:</b> @{user_username} (ID: <b>{user_id}</b>)\n"
#                 f"<b>Банк:</b> {bank}\n"
#                 f"<b>Сумма:</b> {amount} рублей\n\n"
#                 "Подтвердите перевод, если средства поступили."
#             ),
#             reply_markup=keyboard, parse_mode="HTML"
#         )
#     await state.clear()


# @ProfileRouter.callback_query(F.data.startswith("confirm_payment"))
# async def confirm_payment(callback: CallbackQuery):
#     _, user_id, amount, paymemt_id = callback.data.split(':')
#     user_id = int(user_id)
#     amount = int(amount)
#     paymemt_id = int(paymemt_id)
#     if await rq.get_payment_status(paymemt_id) == "pending":
#         await rq.update_payment_status(paymemt_id, "completed")
#         await rq.add_balance(user_id, amount)
#         balance = await rq.get_balance(user_id)
#         await callback.bot.send_message(
#             chat_id=user_id,
#             text=(
#                 f"✅ Средства в размере {amount} рублей зачислены на ваш баланс.\n"
#                 f"<b>💰 Ваш баланс: {balance} ₽</b>\n\n"
#                 "Спасибо за пополнение! 💳"

#             ), reply_markup=kb.inMain,parse_mode="HTML"
#         )
#         await callback.bot.send_message(chat_id=callback.from_user.id, text="✅ Оплата подтверждена, пользователь уведомлен.",reply_markup=kb.inMain)
#         await callback.answer()
#         return
#     else:
#         status = await rq.get_payment_status(paymemt_id)
#         await callback.bot.send_message(chat_id=callback.from_user.id, text=f"Статус заказа: {status}, он больше не требудет подтверждений",reply_markup=kb.inMain)
#         await callback.answer()


# @ProfileRouter.callback_query(F.data.startswith("reject_payment"))
# async def reject_payment(callback: CallbackQuery):
#     await callback.answer()
#     _, user_id, amount, paymemt_id = callback.data.split(':')
#     user_id = int(user_id)
#     amount = int(amount)
#     paymemt_id = int(paymemt_id)
#     if await rq.get_payment_status(paymemt_id) == "pending":
#         await rq.update_payment_status(paymemt_id, "confirmed")
#         await callback.answer()
#         await rq.update_payment_status(paymemt_id, "failed")
#         await callback.bot.send_message(
#             chat_id=user_id,
#             text=(
#                 f"❌ Ваш запрос на пополнение баланса на сумму {amount} рублей отклонен.\n"
#                 "Пожалуйста, напишите в поддержу."
#             ), reply_markup=kb.inMain
#         )
#         await callback.bot.send_message(chat_id=callback.from_user.id, text=" ❌ Отказ оформлен, пользователь уведомлен.", reply_markup=kb.inMain)
#         return
#     else:
#         await callback.answer()
#         status = await rq.get_payment_status(paymemt_id)
#         await callback.bot.send_message(chat_id=callback.from_user.id, text=f"Статус заказа: {status}, он больше не требудет подтверждений",reply_markup=kb.inMain)
