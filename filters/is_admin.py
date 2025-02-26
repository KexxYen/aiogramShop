from aiogram.filters import BaseFilter
from aiogram.types import Message
from db_handler.requests_db import get_adminsIDS  

class IsAdmin(BaseFilter):
    async def __call__(self, message: Message) -> bool:
            self._admin_ids = await get_adminsIDS()
            print(self._admin_ids)
            return message.from_user.id in self._admin_ids