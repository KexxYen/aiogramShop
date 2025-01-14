from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from aiogram.exceptions import TelegramBadRequest
import keyboards.inline_keyboards as kb

class SubscriptionMiddleware(BaseMiddleware):
    def __init__(self, bot, channel_id):
        self.bot = bot
        self.channel_id = channel_id
        super().__init__()

    async def is_subscribed(self, user_id):
        try:
            status = await self.bot.get_chat_member(self.channel_id, user_id)
            return status.status in ("member", "administrator", "creator")
        except TelegramBadRequest:
            return False

    async def __call__(self, handler, event, data):
        user_id = None
        if isinstance(event, Message):
            user_id = event.from_user.id
        elif isinstance(event, CallbackQuery):
            user_id = event.from_user.id

        if user_id and not await self.is_subscribed(user_id):
            if isinstance(event, Message):
                await event.answer(
                    "Чтобы пользоваться ботом, нужно подписаться на наш канал!",
                    reply_markup=kb.notSubscribed
                )
            elif isinstance(event, CallbackQuery):
                await event.answer()
                await event.message.answer("Вы ещё не подписаны. Подпишитесь и нажмите «Проверить подписку».",reply_markup= kb.notSubscribed)
            return

        return await handler(event, data)