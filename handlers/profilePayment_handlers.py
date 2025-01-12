from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, FSInputFile, CallbackQuery, InputMediaPhoto
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
import keyboards.inline_keyboards as kb
import config as cfg
import db_handler.requests as rq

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

    await state.update_data(user_id= callback.from_user.id)
    await state.set_state(Balance.wait_sum)

    await callback.answer()
    await callback.message.edit_media(
        InputMediaPhoto(media=FSInputFile(cfg.balance), caption=f"Напишите сумму пополнения"),
        reply_markup=kb.inMain)

@ProfileRouter.message(Balance.wait_sum)
async def profile(message: Message, state: FSMContext):
    amount = message.text
    if amount.isdigit() and int(amount) > 0:
        await state.update_data(user_id=message.from_user.id, sum=amount)
        await state.set_state(Balance.payment_done)
        await message.answer_photo(
        photo=FSInputFile(cfg.balance),
        caption=(
            f"✨ Переведите {amount} рублей на карту: ✨\n\n"
            f"💳 Номер карты: <code>2200 3005 0544 8215</code>\n"
            f"👤 Получатель: Артём В.\n\n"
            f"❗️ Важно: В комментарии к переводу ничего не пишите.\n"
            f"✅ После оплаты нажмите кнопку «Я отправил перевод»."
        ),
    parse_mode="HTML",
    reply_markup=kb.paymentDone
)
    else:
        await message.answer(
            text="❗Сообщение должно содержать только положительные цифры❗",
            reply_markup=kb.inMain,
        )

@ProfileRouter.callback_query(F.data == "paymentDone")
async def paymentDone(callback: CallbackQuery, state: FSMContext):
    await state.set_state(Balance.wait_receipt)
    await callback.message.edit_media(
        InputMediaPhoto(
            media=FSInputFile(cfg.balance),
            caption=(
                "📄 Пожалуйста, отправьте в бота <u>чек об оплате</u> в формате файла (PDF) для подтверждения перевода.\n\n"
                "❌ <b>Обратите внимание: отправка скриншотов не принимается!</b>"
            ),
            parse_mode="HTML"
        ),
        reply_markup=kb.inMain
    )



@ProfileRouter.message(Balance.wait_receipt)
async def profile(message: Message, state: FSMContext):
    if not message.document:
        await message.answer(
            text="Пожалуйста, отправьте чек в формате PDF.", 
            reply_markup=kb.inMain
        )
        return

    data = await state.get_data()
    user_id = data.get('user_id')
    amount = data.get('sum')
    user_username = message.from_user.username or 'Не указан'
    admins = await rq.get_adminsIDS()
    payment_id = await rq.add_payment(tg_id=int(user_id), amount=float(amount))

    await message.answer(
        text=(
            "Отлично!✅ Твоя заявка на пополнение баланса отправлена администраторам.\n"
            "Как только администратор подтвердит перевод, средства будут зачислены на ваш баланс!💰"
        ), reply_markup= kb.inMain
    )

    file_id = message.document.file_id

    for admin in admins:
        print(admin)
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Перевод пришел", callback_data=f"confirm_payment:{user_id}:{amount}:{payment_id}")],
            [InlineKeyboardButton(text="Перевод не пришел", callback_data=f"reject_payment:{user_id}:{amount}:{payment_id}")]
        ])
        # Отправка чека и текста админу
        sent_message = await message.bot.send_document(
            chat_id=admin,
            document=file_id,
            caption=(
                f"💰 Новый запрос на пополнение баланса:\n\n"
                f"Пользователь: @{user_username} (ID: {user_id})\n"
                f"Сумма: {amount} рублей\n\n"
                "Подтвердите перевод, если средства поступили."
            ),
            reply_markup=keyboard
        )
    await state.clear()


@ProfileRouter.callback_query(F.data.startswith("confirm_payment"))
async def confirm_payment(callback: CallbackQuery):
    _, user_id, amount, paymemt_id = callback.data.split(':')
    user_id = int(user_id)
    amount = int(amount)
    paymemt_id = int(paymemt_id)
    if await rq.get_payment_status(paymemt_id) == "pending":
        await rq.update_payment_status(paymemt_id, "confirmed")
        await rq.add_balance(user_id, amount)
        await callback.bot.send_message(
            chat_id=user_id,
            text=(
                f"✅ Средства в размере {amount} рублей зачислены на ваш баланс.\n"
                "Спасибо за пополнение! 💳"
            ), reply_markup=kb.inMain
        )
        await callback.bot.send_message(chat_id=callback.from_user.id, text="Оплата подтверждена, пользователь уведомлен.",reply_markup=kb.inMain)
        return
    else:
        status = await rq.get_payment_status(paymemt_id)
        await callback.bot.send_message(chat_id=callback.from_user.id, text=f"Статус заказа: {status}, он больше не требудет подтверждений",reply_markup=kb.inMain)


@ProfileRouter.callback_query(F.data.startswith("reject_payment"))
async def reject_payment(callback: CallbackQuery):
    await callback.answer()
    _, user_id, amount, paymemt_id = callback.data.split(':')
    user_id = int(user_id)
    amount = int(amount)
    paymemt_id = int(paymemt_id)
    if await rq.get_payment_status(paymemt_id) == "pending":
        await rq.update_payment_status(paymemt_id, "confirmed")
        await callback.answer()
        await rq.update_payment_status(paymemt_id, "reject")
        await callback.bot.send_message(
            chat_id=user_id,
            text=(
                f"❌ Ваш запрос на пополнение баланса на сумму {amount} рублей отклонен.\n"
                "Пожалуйста, напишите в поддержу."
            ), reply_markup=kb.inMain
        )
        await callback.bot.send_message(chat_id=callback.from_user.id, text="Отказ оформлен, пользователь уведомлен.", reply_markup=kb.inMain)
        return
    else:
        await callback.answer()
        status = await rq.get_payment_status(paymemt_id)
        await callback.bot.send_message(chat_id=callback.from_user.id, text=f"Статус заказа: {status}, он больше не требудет подтверждений",reply_markup=kb.inMain)
