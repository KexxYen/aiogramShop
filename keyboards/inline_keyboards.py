from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from config import *
point = [
        {'name': '1000 В-баксов', 'callback': '1000VBucks', 'price': 650},
        {'name': '🔥2000 В-баксов🔥', 'callback': '2000VBucks', 'price': 1250},
        {'name': '2800 В-баксов', 'callback': '2800VBucks', 'price': 1550},
        {'name': '5000 В-баксов', 'callback': '5000VBucks', 'price': 2550},
        {'name': '7800 В-баксов', 'callback': '7800VBucks', 'price': 3950},
        {'name': '13500 В-баксов', 'callback': '13500VBucks', 'price': 5750},
        {'name': '27000 В-баксов', 'callback': '27000VBucks', 'price': 11350}
        ]
bundles = [
    {
        'name': 'Отряд Fortnite',
        'callback': 'FortniteCrew',
        'description': None,
        'price': 859
    },
    {
        'name': 'Боевой пропуск',
        'callback': 'BattlePass',
        'description': None,
        'price': 679
    },
    {
        'name': 'Охота на вампиров',
        'callback': 'LetsHuntVampiresQuestPack',
        'description': (
            "— Экипировка Хакару + стиль LEGO®\n"
            "— Рюкзак «Фолиант охотника»\n"
            "— Кирка «Гнев и скорбь»\n"
            "— Получите до 1500 В-баксов за выполнение соответствующих испытаний!"
        ),
        'price': 959
    },
    {
        'name': 'Зловещий курьер',
        'callback': 'UntaskdCourierPack',
        'description': (
            "Все режимы:\n"
            "– Экипировка Обсидианового Сида со стилем LEGO®\n"
            "– Украшение на спину «База данных»\n"
            "– Кирка «Тёмная антенна»\n\n"
            "«Сражение с Бурей»:\n"
            "– Доступ к PvE-кампании «Сражение с Бурей»\n"
            "– Испытания Обсидианового Сида: до 1 500 В-баксов за ежедневные задания"
        ),
        'price': 1249
    },
    {
        'name': 'Кошмарный рык',
        'callback': 'NightmareRoar',
        'description': (
            "— 600 В-баксов\n"
            "— Экипировка Собакена + стиль LEGO®\n"
            "— Рюкзак «Собачья награда»\n"
            "— Кирка «Горящий метатель»"
        ),
        'price': 329
    },
    {
        'name': 'Буревой ворон',
        'callback': 'StormWildRavenStarterPack',
        'description': (
            "— Экипировка Ворона + стиль LEGO®\n"
            "— Комплект декора «Покои Ворона»"
        ),
        'price': 379
    },
    {
        'name': 'Клуб высоких ставок',
        'callback': 'HighStakesClubPack',
        'description': (
            "— Экипировка Багровой Аони\n"
            "— Украшение «Мантия Аони»\n"
            "— Кирка «Держатель клятвы»\n"
            "— Обёртка «Геральдический знак»\n"
            "— Экипировка несравненного Люсьена Уэста\n"
            "— Украшение «Золотой Луи»\n"
            "— Кирка «Позолоченный шип»\n"
            "— Обёртка «Кредо Люсьена»\n"
            "— Экипировка охотницы Хэлси\n"
            "— Украшение «Запасные клыки»\n"
            "— Кирка «Двойной укус»\n"
            "— Обёртка «Убийственная мода»\n"
            "\nПримечание: ко всем экипировкам прилагается стиль LEGO®."
        ),
        'price': 979
    },
    {
        'name': 'Королевство Кои',
        'callback': 'KoiKingdomPack',
        'description': (
            "— Экипировка Кои Атташе\n"
            "— Украшение на спину «Глубоководник»\n"
            "— Кирка «Алые электродубинки»\n"
            "— Экипировка Кои Зеро\n"
            "— Украшение на спину «Космо-бездна»\n"
            "— Кирка «Алый плавник»\n"
            "— Экипировка Кои Тигусы\n"
            "— Украшение на спину «Зайка-счастливчик»\n"
            "— Кирка «Боевые плавники»\n"
            "— Обёртка «Чешуя удачи»\n"
            "— Экран загрузки «Кои-герои»\n"
            "\nПримечание: ко всем экипировкам прилагается стиль LEGO®."
        ),
        'price': 979
    },
        {
        'name': 'Крестоносец в Маске',
        'callback': 'BatmanCapedCrusaderPack',
        'description': (
            "— Экипировка классического Бэтмена\n"
            "— Украшение на спину «Плащ Бэтмена» (комикс)\n"
            "— Экипировка Тёмного рыцаря из киновселенной\n"
            "— Украшение на спину «Плащ Тёмного рыцаря» (фильм)\n"
            "— Кирка «Бэт-топор»\n"
            "— Дельтаплан «Бэтвинг»\n"
        ),
        'price': 1159
    }
]

main = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🛒 Магазин", callback_data="shop"), InlineKeyboardButton(text="👤 Профиль", callback_data="profile")],
    [InlineKeyboardButton(text="🧑‍💻 Поддержка", callback_data="contacts"), InlineKeyboardButton(text="💬 Отзывы", url="https://t.me/fortbucks_reviews")],
    [InlineKeyboardButton(text="✅ Гарантии", url="https://telegra.ph/Garantii-01-06-5")]
])

inMain = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="В главное меню", callback_data= "back")],

])

notSubscribed = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="Подписаться на канал", url=f"https://t.me/{ChannelID.lstrip('@')}")],
        [InlineKeyboardButton(text="Проверить подписку", callback_data="check_subscription")]
])

adm = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Изменение товаров⚙️", callback_data="editproduct"), InlineKeyboardButton(text="Изменение листов", callback_data="editlist") ],
    [InlineKeyboardButton(text="Добавить баланс", callback_data="addbalance"), InlineKeyboardButton(text="Статистика", callback_data="statistic"), ],
    [InlineKeyboardButton(text="назад",callback_data="back")],
])

adm_add_balance = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="ДА", callback_data= "add"), InlineKeyboardButton(text="Нет, в админ панель", callback_data= "admin_panel")],
    [InlineKeyboardButton(text="В главное меню", callback_data= "back")]
])

inAdminPanel = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="В админ панель", callback_data= "admin_panel"),InlineKeyboardButton(text="В главное меню", callback_data= "back")]
])


adm_edit_product = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Добавить позицию", callback_data= "add_product"),InlineKeyboardButton(text="Удалить позицию", callback_data= "delete_product")],
    [InlineKeyboardButton(text="В главное меню", callback_data= "back"), InlineKeyboardButton(text="В админ панель", callback_data= "admin_panel")]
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




contacts = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="📢 Телеграм канал", url="https://t.me/Fortbucks_shop")],
    [InlineKeyboardButton(text="👤 Администратор №1", url="https://t.me/fortbucks_support"), InlineKeyboardButton(text="👤 Администратор №2", url="https://t.me/FortBucksSupport")],
    [InlineKeyboardButton(text= "🔙 Назад", callback_data= "back")]
])

profile = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="💸 Пополнить баланс", callback_data="balance")],
    [InlineKeyboardButton(text= "🔙 Назад", callback_data= "back")]
])
paymentDone = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Я отправил перевод", callback_data= "paymentDone")]
])



shop = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🎮 Fortnite", callback_data= "fortnite")],
    [InlineKeyboardButton(text= "🔙 Назад", callback_data= "back")]
])

shopFortnite = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="💎 В-баксы", callback_data= "product:vbucks"), InlineKeyboardButton(text="🎁 Наборы", callback_data= "product:bundles")],
    [InlineKeyboardButton(text= "🔙 Назад", callback_data= "back")]
])

productvbucks = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🛒 Купить", callback_data= "buy")],
    [InlineKeyboardButton(text= "🔙 Назад", callback_data= "product:vbucks")]
])
productbundles = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🛒 Купить", callback_data= "buy")],
    [InlineKeyboardButton(text= "🔙 Назад", callback_data= "product:bundles")]
])

buyProduct = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="✅ Оплатить ✅", callback_data= "pay")],
    [InlineKeyboardButton(text= "🔙 Назад", callback_data= "back")]
])
notpay = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="В профиль", callback_data= "profile")],
])

async def BulderKeyboards(list, callback_back, callback_product, adjust):
    keyboard = InlineKeyboardBuilder()
    for l in list:
            keyboard.add(InlineKeyboardButton(text=f"{l["name"]}", callback_data=f"{callback_product}:{l["callback"]}"))

    keyboard.add(InlineKeyboardButton(text="🔙 Назад", callback_data=callback_back))
    return keyboard.adjust(adjust).as_markup()