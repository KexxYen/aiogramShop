from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from config import ChannelID
import db_handler.requests_db as rq

"""Основные клавиатуры"""
main = InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="🛒 Магазин", callback_data="shop"), 
          InlineKeyboardButton(text="👤 Профиль", callback_data="profile")
    ],
    [
          InlineKeyboardButton(text="🧑‍💻 Поддержка", callback_data="contacts"),
            InlineKeyboardButton(text="💬 Отзывы", url="https://t.me/fortbucks_reviews")
    ],
    [
          InlineKeyboardButton(text="✅ Гарантии", url="https://telegra.ph/Garantii-01-06-5")
    ]
])

inMain = InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="В главное меню", callback_data= "back")
    ],

])

profile = InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="В профиль", callback_data= "profile")
    ],
    [
          InlineKeyboardButton(text="В главное меню", callback_data= "back")
    ]
])
notSubscribed = InlineKeyboardMarkup(
    inline_keyboard=[
        [
              InlineKeyboardButton(text="Подписаться на канал", url=f"https://t.me/{ChannelID.lstrip('@')}")
        ],
        [
              InlineKeyboardButton(text="Проверить подписку", callback_data="check_subscription")
        ]
])

contacts = InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="📢 Телеграм канал", url="https://t.me/Fortbucks_shop")
    ],
    [
          InlineKeyboardButton(text="👤 Администратор №1", url="https://t.me/fortbucks_support"), 
          InlineKeyboardButton(text="👤 Администратор №2", url="https://t.me/FortBucksSupport")
    ],
    [
          InlineKeyboardButton(text= "🔙 Назад", callback_data= "back")
    ]
])

async def create_profile_keyboard(user_id):
    builder = InlineKeyboardBuilder()
    builder.button(text="💸 Пополнить баланс", callback_data="balance")

    orders = await rq.get_user_offers_pending(user_id)
    orders_count = len(orders) if orders else 0

    if orders_count > 0:
        builder.button(text=f"Заказы в обработке ({orders_count})", callback_data=f"offers_pending")

    builder.button(text="🔙 Назад", callback_data="back")
    return builder.adjust(1).as_markup()

async def UserOffersBuilderKeyboards(user_id):
    list = await rq.get_user_offers_pending(user_id)
    keyboard = InlineKeyboardBuilder()
    for l in list:
        keyboard.add(InlineKeyboardButton(
            text=f"№{l['order_number']}",
            callback_data=f"offers_in_pending:{l['order_number']}"
        ))
    keyboard.add(InlineKeyboardButton(text="🔙 Назад", callback_data="back"))
    return keyboard.adjust(1).as_markup()


payment_methods =  InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="💸 СПБ", callback_data="Paypalych_balance")
    ],
    [
          InlineKeyboardButton(text="💸 Переводом на карту", callback_data="transfer_to_card")
    ],
    [
          InlineKeyboardButton(text= "🔙 Назад", callback_data= "back")
    ]
])

paymentDone = InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="Я отправил перевод", callback_data= "paymentDone")
    ],
    [
          InlineKeyboardButton(text= "🔙 Назад", callback_data= "balance")
    ]
])





"""Клавиатуры админ-панели"""
adm = InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="🛒Изменение товаров", callback_data="editproduct"), 
          InlineKeyboardButton(text="🗺️Изменение листов", callback_data="editlist") 
    ],
    [
          InlineKeyboardButton(text="💸Добавить баланс", callback_data="addbalance"), 
          InlineKeyboardButton(text="📈Статистика", callback_data="statistic"), 
    ],
    [
          InlineKeyboardButton(text="⏳Ожидающие заказы", callback_data="orderspending")
    ],
    [
          InlineKeyboardButton(text="🔙назад", callback_data="back")
    ],
])

adm_order = InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="К заказам", callback_data="orderspending"), 
          InlineKeyboardButton(text="В главное меню", callback_data="back") 
    ],
])

adm_add_balance = InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="ДА", callback_data= "add"), 
          InlineKeyboardButton(text="Нет, в админ панель", callback_data= "admin_panel")
    ],
    [
          InlineKeyboardButton(text="В главное меню", callback_data= "back")
    ]
])

inAdminPanel = InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="В админ панель", callback_data= "admin_panel"),
          InlineKeyboardButton(text="В главное меню", callback_data= "back")
    ]
])


adm_edit_product = InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="Добавить позицию", callback_data= "add_product"),
          InlineKeyboardButton(text="Удалить позицию", callback_data= "delete_product")
    ],
    [
          InlineKeyboardButton(text="В главное меню", callback_data= "back"),
          InlineKeyboardButton(text="В админ панель", callback_data= "admin_panel")
    ]
])

deletecategory = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="V-bucks", callback_data="deleteproduct:vbucks"),
        InlineKeyboardButton(text="Bundles", callback_data="deleteproduct:bundles")
    ],
    [
          InlineKeyboardButton(text="назад", callback_data= "editproduct"), 
    ]

])

replacecategory = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="V-bucks", callback_data="listreplace:vbucks"),
        InlineKeyboardButton(text="Bundles", callback_data="listreplace:bundles")
    ],
    [
          InlineKeyboardButton(text="назад", callback_data= "editproduct"), 
    ]

])

replaceready = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="✅Подтвердить", callback_data="replaceready"),
    ],
    [
          InlineKeyboardButton(text="назад", callback_data= "editlist"), 
    ]

])

delete = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="❌Удалить", callback_data="readyfordel"),
        InlineKeyboardButton(text="В админ панель", callback_data="admin_panel")
    ]
])

vbucksvsbundles = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="V-bucks", callback_data="addproduct:vbucks"),
        InlineKeyboardButton(text="Bundles", callback_data="addproduct:bundles")
    ]
])

adm_add_or_no = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="✅Сохранить", callback_data="addProduct"),
        InlineKeyboardButton(text="В админ панель", callback_data="admin_panel")
    ]
])

start_offer = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="Начать чат", callback_data="start_chat"),
        InlineKeyboardButton(text="В админ панель", callback_data="admin_panel")
    ]
])





"""Магазин/покупка"""

shop = InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="🎮 Fortnite", callback_data= "fortnite")
    ],
    [
          InlineKeyboardButton(text= "🔙 Назад", callback_data= "back")
    ]
])

shop_vbucks_presents = InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="Выбрать кол-во В-баксов", callback_data= "amountvucks")
    ],
    [
          InlineKeyboardButton(text= "🔙 Назад", callback_data= "back")
    ]
])

shopFortnite = InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="💎 В-баксы", callback_data= "product:vbucks"),
          InlineKeyboardButton(text="🎁 Наборы", callback_data= "product:bundles")
    ],
    [
          InlineKeyboardButton(text= "⭐️ В-баксы подарком", callback_data= "presentsvbucks")
    ],
    [
          InlineKeyboardButton(text= "🔙 Назад", callback_data= "back")
    ]
])

productvbucks = InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="🛒 Купить", callback_data= "buy")   
    ],
    [
          InlineKeyboardButton(text= "🔙 Назад", callback_data= "product:vbucks")
    ]
])

productbundles = InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="🛒 Купить", callback_data= "buy")
    ],
    [
          InlineKeyboardButton(text= "🔙 Назад", callback_data= "product:bundles")
    ]
])

buyProduct = InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="✅ Оплатить ✅", callback_data= "pay")
    ],
    [
          InlineKeyboardButton(text= "🔙 Назад", callback_data= "back")
    ]
])

notpay = InlineKeyboardMarkup(inline_keyboard=[
    [
          InlineKeyboardButton(text="В профиль", callback_data= "profile")
    ],
])


"""Функции"""
async def BulderKeyboards(list, callback_back, callback_product, adjust):
    keyboard = InlineKeyboardBuilder()
    for l in list:
            keyboard.add(InlineKeyboardButton(text=f"{l['name']}", callback_data=f"{callback_product}:{l['callback']}"))

    keyboard.add(InlineKeyboardButton(text="🔙 Назад", callback_data=callback_back))
    return keyboard.adjust(adjust).as_markup()

async def OffersBuilderKeyboards(list, callback_back, callback_buttons, adjust=1):
    keyboard = InlineKeyboardBuilder()
    for l in list:
        user = await rq.get_user("tg_id", l["tg_id"])
        username = user["tg_username"] if user and user["tg_username"] else "Без имени"

        keyboard.add(InlineKeyboardButton(
            text=f"№{l['order_number']} | @{username}",
            callback_data=f"{callback_buttons}:{l['order_number']}"
        ))
    keyboard.add(InlineKeyboardButton(text="🔙 Назад", callback_data=callback_back))
    return keyboard.adjust(adjust).as_markup()



# async def BuilderButton(button_name, callback_buttons):
#     keyboard = InlineKeyboardBuilder()
#     keyboard.add(InlineKeyboardButton(text=button_name, callback_data=f"{}"))

#     keyboard.add(InlineKeyboardButton(text="🔙 Назад", callback_data=callback_back))
#     return keyboard.adjust(adjust).as_markup()