from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, FSInputFile, CallbackQuery, InputMediaPhoto
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
import keyboards.keyboards as kb
from config import *
from filters.is_admin import IsAdmin
import db_handler.requests as rq

AdminPanelRouter = Router()