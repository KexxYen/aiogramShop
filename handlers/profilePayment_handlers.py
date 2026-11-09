import hashlib
import hmac
import logging
import os
import sys
import uuid
from decimal import Decimal, InvalidOperation

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, FSInputFile, CallbackQuery, InputMediaPhoto
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
import keyboards.inline_keyboards as kb
from datetime import datetime, timedelta, timezone
import pytz 

import config as cfg
import db_handler.requests_db as rq
import random
import httpx
from fastapi import FastAPI, Form, HTTPException
from filters.is_admin import IsAdmin

ProfileRouter = Router()

class Balance(StatesGroup):
    wait_sum = State()
    payment_method = State()
    payment_done = State()
    wait_receipt = State()

@ProfileRouter.callback_query(F.data == "profile")
async def profile(callback: CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    balance = await rq.get_balance(user_id)

    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(cfg.profile), caption = (
                                            f"👋 Добро пожаловать в ваш личный кабинет, {callback.from_user.first_name}!\n\n"
                                            f"🆔 <b>Ваш ID:</b> <code>{user_id}</code>\n"
                                            f"💰 <b>Ваш баланс:</b> {balance} ₽\n"), 
                                            parse_mode="HTML"),
                                            reply_markup=await kb.create_profile_keyboard(user_id)
    )

@ProfileRouter.callback_query(F.data == "offers_pending")
async def get_user_offers(callback: CallbackQuery):
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(cfg.balance), caption=f"Ваши заказы в очереди. Нажмите на заказ, если вы на связи и готовы приступить к его выполнению\n\n🕒 Время работы — 11:00 - 00:00 МСК"),
        reply_markup=await kb.UserOffersBuilderKeyboards(callback.from_user.id))

@ProfileRouter.callback_query(F.data.startswith("offers_in_pending"))
async def get_user_offer(callback: CallbackQuery):
    _, order_num = callback.data.split(":")
    
    order = await rq.get_offer_data(order_num)
    if not order:
        await callback.answer("Ошибка: заказ не найден!", show_alert=True)
        return

    moscow_tz = pytz.timezone('Europe/Moscow')
    now = datetime.now(moscow_tz)
    print(now)

    if order.last_click_at:
        last_click_time = order.last_click_at.replace(tzinfo=timezone(timedelta(hours=3)))
        print(f"Текущее время: {now}")
        print(f"Время последнего клика: {last_click_time}")
        print(f"Разница во времени: {(now - last_click_time).total_seconds()} секунд")
        if now - last_click_time < timedelta(minutes=10):
            await callback.answer("Вы уже нажимали недавно. Подождите 10 минут!", show_alert=True)
            return

    await rq.update_last_click_time(order_num)

    admins = await rq.get_adminsIDS()
    for admin in admins:
        await cfg.bot.send_message(
            chat_id=admin,
            text=f"📢 Пользователь @{callback.from_user.username} ({callback.from_user.id}) готов к выполнению №{order_num}!"
        )

    await callback.answer("Администратор уведомлен!", show_alert=True)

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
    amount_text = (message.text or "").strip()
    if not amount_text.isascii() or not amount_text.isdigit():
        await message.answer(
            text="<b>❗Сообщение должно содержать только положительные цифры и сумма должна быть от 10₽ до 20 000₽❗</b>",
            reply_markup=kb.inMain,
            parse_mode="HTML",
        )
        return

    amount = int(amount_text)
    if not 10 <= amount < 20000:
        await message.answer(
            text="<b>❗Сообщение должно содержать только положительные цифры и сумма должна быть от 10₽ до 20 000₽❗</b>",
            reply_markup=kb.inMain,
            parse_mode="HTML",
        )
        return

    payment = await create_payment(message.from_user.id, amount)
    if payment is not None:
        try:
            await rq.add_payment(
                tg_id=message.from_user.id,
                amount=Decimal(amount),
                recipient_bank="PayPalych",
                provider_bill_id=payment["bill_id"],
            )
        except Exception:
            logging.exception("Не удалось сохранить счет PayPalych")
            payment = None

    if payment is None and not cfg.payment:
        await message.answer(
            "Не удалось создать счёт. Попробуйте ещё раз позже.",
            reply_markup=kb.inMain,
        )
        await state.clear()
        return

    await state.update_data(amount=amount)
    await state.set_state(Balance.payment_method)
    payment_methods = kb.create_payment_methods(
        payment["payment_url"] if payment else None,
        has_card_transfer=bool(cfg.payment),
    )
    await message.answer_photo(
        photo=FSInputFile(cfg.balance),
        caption=(
            f"Счёт на {amount} рублей создан. Выберите способ оплаты."
            if payment
            else "Оплата через СБП временно недоступна. Выберите перевод на карту."
        ),
        reply_markup=payment_methods,
    )


async def create_payment(user_id: int, amount: int):
    if not cfg.PAYPALYCH_API_KEY or not cfg.PAYPALYCH_SHOP_ID:
        return None

    url = "https://pal24.pro/api/v1/bill/create"
    headers = {"Authorization": f"Bearer {cfg.PAYPALYCH_API_KEY}"}
    data = {
        "amount": amount,
        "order_id": f"fortbucks_{uuid.uuid4().hex}",
        "description": f"Пополнение баланса для {user_id}",
        "type": "normal",
        "shop_id": cfg.PAYPALYCH_SHOP_ID,
        "currency_in": "RUB",
        "custom": f"{str(user_id)}_{amount}",
        "payer_pays_commission": 1,
        "name": "Пополнение баланса",
        "ttl": 300
    }

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(url, headers=headers, data=data)
            response.raise_for_status()
            result = response.json()
    except (httpx.HTTPError, ValueError):
        logging.exception("Не удалось создать счёт PayPalych")
        return None

    if isinstance(result, dict) and str(result.get("success")).lower() == "true":
        bill_id = result.get("bill_id")
        payment_url = result.get("link_page_url") or result.get("link_url")
        if bill_id and payment_url:
            return {"bill_id": str(bill_id), "payment_url": payment_url}
    return None  # Ошибка

app = FastAPI()

@app.post("/postback")
async def postback_handler(
    Status: str = Form(...),      # Статус платежа (SUCCESS / FAIL)
    InvId: str = Form(...),       # ID заказа
    OutSum: str = Form(...),      # Сумма платежа
    SignatureValue: str = Form(...),
):
    signature_source = f"{OutSum}:{InvId}:{cfg.PAYPALYCH_SIGNATURE_TOKEN}"
    expected_signature = hashlib.md5(signature_source.encode("utf-8")).hexdigest().upper()
    if not hmac.compare_digest(SignatureValue.strip().upper(), expected_signature):
        raise HTTPException(status_code=403, detail="Invalid payment signature")

    try:
        amount = Decimal(OutSum)
    except InvalidOperation as error:
        raise HTTPException(status_code=400, detail="Invalid payment amount") from error
    if not amount.is_finite() or amount <= 0:
        raise HTTPException(status_code=400, detail="Invalid payment amount")

    status = Status.upper()
    if status in {"FAIL", "CANCELLED"}:
        result = await rq.fail_paypalych_payment(InvId)
        if result == "not_found":
            raise HTTPException(status_code=404, detail="Payment invoice not found")
        return {"message": "Payment not successful"}
    if status not in {"SUCCESS", "OVERPAID"}:
        return {"message": "Payment status ignored"}

    result, user_id = await rq.complete_paypalych_payment(InvId, amount)
    if result == "not_found":
        raise HTTPException(status_code=404, detail="Payment invoice not found")
    if result == "amount_mismatch":
        raise HTTPException(status_code=409, detail="Payment amount does not match")
    if result == "user_not_found":
        raise HTTPException(status_code=500, detail="Payment user not found")
    if result == "already_completed":
        return {"message": "OK"}
    if result != "completed":
        raise HTTPException(status_code=409, detail="Payment is not pending")

    await cfg.bot.send_message(
        chat_id=user_id,
        text=f"✅ Ваш баланс пополнен на {amount}₽!",
        reply_markup=kb.inMain,
    )
    return {"message": "OK"}

@ProfileRouter.callback_query(F.data == "transfer_to_card")
async def transfer_to_card(callback: CallbackQuery, state: FSMContext):
    if not cfg.payment:
        await callback.answer("Перевод на карту временно недоступен.", show_alert=True)
        return

    data = await state.get_data()
    amount = data.get("amount")
    if amount is None:
        await callback.answer("Сначала укажите сумму пополнения.", show_alert=True)
        return
    card = random.choice(cfg.payment)

    await state.update_data(sum=amount, bank=card['bank'])
    await state.set_state(Balance.payment_done)

    await callback.message.answer_photo(
    photo=FSInputFile(cfg.balance),
    caption=(
            f"✨ <b>Переведите {amount} рублей на карту: ✨</b>\n\n"
            f"💳 <b>Номер карты:</b> <code>{card['card']}</code>\n"
            f"👤 <b>Получатель:</b> {card['card_name']}\n"
            f"🏦 <b>Банк:</b> {card['bank']}\n\n"
            f"❗️ <b>Важно: В комментарии к переводу ничего не пишите.</b>\n\n"
            f"✅ <b>После оплаты нажмите кнопку «Я отправил перевод».</b>"
        ),
    parse_mode="HTML",
    reply_markup=kb.paymentDone
    )


@ProfileRouter.callback_query(F.data == "paymentDone")
async def paymentDone(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Balance.wait_receipt)
    await callback.message.edit_media(
        InputMediaPhoto(
            media=FSInputFile(cfg.balance),
            caption=(
                "📄 Пожалуйста, отправьте в бота <u>чек об оплате</u> в формате файла (PDF) для подтверждения перевода.\n\n"
                "❌ <b>Обратите внимание: отправка скриншотов не принимается!</b>\n\n"
                "<a href='https://telegra.ph/Kak-otpravit-chek-ob-oplate-02-21'>Как отправить чек в формате PDF?</a>"
            ),
            parse_mode="HTML"
        ),
        reply_markup=kb.inMain
    )



@ProfileRouter.message(Balance.wait_receipt)
async def profile(message: Message, state: FSMContext):
    data = await state.get_data()
    user_id = data.get('user_id')
    print(user_id)
    if not message.document:
        await message.answer(
            text=("Пожалуйста, отправьте чек в формате PDF.\n\n"
                  "<a href='https://telegra.ph/Kak-otpravit-chek-ob-oplate-02-21'>Как отправить чек в формате PDF?</a>"), 
            reply_markup=kb.inMain, parse_mode="HTML"
        )
        return

    data = await state.get_data()
    user_id = data.get('user_id')
    amount = data.get('sum')
    bank = data.get('bank')
    user_username = message.from_user.username or 'Не указан'
    admins = await rq.get_adminsIDS()
    payment_id = await rq.add_payment(
        tg_id=int(user_id),
        amount=Decimal(str(amount)),
        recipient_bank=bank,
    )

    await message.answer(
        text=(
            "<b>✅ Отлично! Твоя заявка на пополнение баланса отправлена администраторам.</b>\n"
            "Как только администратор подтвердит перевод, средства будут зачислены на ваш баланс!💰\n\n"
            "🕒 Время работы — <b>11:00 - 00:00 МСК</b>"
        ), parse_mode= "HTML", reply_markup= kb.inMain
    )

    file_id = message.document.file_id

    for admin in admins:
        print(admin)
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Перевод пришел", callback_data=f"confirm_payment:{payment_id}")],
            [InlineKeyboardButton(text="Перевод не пришел", callback_data=f"reject_payment:{payment_id}")]
        ])

        sent_message = await message.bot.send_document(
            chat_id=admin,
            document=file_id,
            caption=(
                f"<b>💰 Новый запрос на пополнение баланса:</b>\n\n"
                f"<b>Пользователь:</b> @{user_username} (ID: <b>{user_id}</b>)\n"
                f"<b>Банк:</b> {bank}\n"
                f"<b>Сумма:</b> {amount} рублей\n\n"
                "Подтвердите перевод, если средства поступили."
            ),
            reply_markup=keyboard, parse_mode="HTML"
        )
    await state.clear()


@ProfileRouter.callback_query(F.data.startswith("confirm_payment:"), IsAdmin())
async def confirm_payment(callback: CallbackQuery):
    await callback.answer()
    try:
        payment_id = int(callback.data.split(":", 1)[1])
    except (AttributeError, ValueError):
        await callback.message.answer("Не удалось прочитать номер платежа.")
        return

    status, user_id, amount = await rq.complete_manual_payment(payment_id)
    if status == "completed":
        balance = await rq.get_balance(user_id)
        await callback.bot.send_message(
            chat_id=user_id,
            text=(
                f"<b>✅ Баланс пополнен на {amount} рублей</b>\n"
                f"<b>💰 Ваш баланс: {balance} ₽</b>\n\n"
                "Спасибо за пополнение! 💳"

            ), reply_markup=kb.inMain,parse_mode="HTML"
        )
        await callback.message.answer("✅ Оплата подтверждена, пользователь уведомлен.")
    else:
        await callback.message.answer(f"Платеж не подтверждён. Текущий статус: {status}.")


@ProfileRouter.callback_query(F.data.startswith("reject_payment:"), IsAdmin())
async def reject_payment(callback: CallbackQuery):
    await callback.answer()
    try:
        payment_id = int(callback.data.split(":", 1)[1])
    except (AttributeError, ValueError):
        await callback.message.answer("Не удалось прочитать номер платежа.")
        return

    status, user_id, amount = await rq.reject_manual_payment(payment_id)
    if status == "failed":
        await callback.bot.send_message(
            chat_id=user_id,
            text=(
                f"❌ Ваш запрос на пополнение баланса на сумму {amount} рублей отклонен.\n"
                "Пожалуйста, напишите в поддержу."
            ), reply_markup=kb.inMain
        )
        await callback.message.answer("❌ Запрос отклонён.")
    else:
        await callback.message.answer(f"Запрос не отклонён. Текущий статус: {status}.")
