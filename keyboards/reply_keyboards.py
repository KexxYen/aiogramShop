from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

vbucksvsbundles = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="V-bucks"), KeyboardButton(text="Bundles")]],
        resize_keyboard=True
)

offer = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="✅ Завершить заказ"), KeyboardButton(text="⏳ Отложить заказ!"), KeyboardButton(text="❌ Отменить заказ!")],
        [KeyboardButton(text="☁️Приветствие"), KeyboardButton(text="☁️Код с почты (логин)"), KeyboardButton(text="☁️Код с почты (смена региона)"),KeyboardButton(text="☁️Прощание + отзыв")],
        ], resize_keyboard=True)
