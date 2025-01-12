from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

vbucksvsbundles = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="V-bucks"), KeyboardButton(text="Bundles")]],
        resize_keyboard=True
)