from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

point = [
        {'name': '1000 В-баксов', 'callback': '1000VBucks', 'price': 650},
        {'name': '🔥2000 В-баксов🔥', 'callback': '2000VBucks', 'price': 1250},
        {'name': '2800 В-баксов', 'callback': '2800VBucks', 'price': 1550},
        {'name': '5000 В-баксов', 'callback': '5000VBucks', 'price': 2550},
        {'name': '7800 В-баксов', 'callback': '7800VBucks', 'price': 3950},
        {'name': '13500 В-баксов', 'callback': '13500VBucks', 'price': 5750},
        {'name': '27000 В-баксов', 'callback': '27000VBucks', 'price': 11250}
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
        'name': 'Кто смеётся последним',
        'callback': 'TheLastLaughBundle',
        'description': (
            "— Экипировка Джокера + стиль LEGO®\n"
            "— Рюкзак «Торжество веселья»\n"
            "— Кирка «Плохая шутка»\n"
            "— Кирка «Месть Джокера»\n"
            "— Возд. след «Выбери карту»\n"
            "— Экипировка Плюща + стиль LEGO®\n"
            "— Рюкзак «Хищное растение»\n"
            "— Кирка «Лоза Ядовитого Плюща»\n"
            "— Экипировка Мидаса + стиль LEGO®\n"
            "— Рюкзак «Мантия Мидаса»\n"
            "— Кирка «Тайный советник»\n"
            "— 1000 В-баксов"
        ),
        'price': 2479
    },
    {
        'name': 'Вечное странствие',
        'callback': 'InfiniteDriftPack',
        'description': (
            "— Экипировка Ронина + стиль LEGO®\n"
            "— Рюкзак «Клетка разлома»\n"
            "— Кирка «Скелетная коса»\n"
            "— Экипировка Скитальца + стиль LEGO®\n"
            "— Рюкзак «Защитник разлома»\n"
            "— Кирка «Полумесяцы разлома»\n"
            "— Экипировка Карася + стиль LEGO®\n"
            "— Рюкзак «Подводный кувшин»\n"
            "— Кирка «Магический трезубец»"
        ),
        'price': 1199
    },
    {
        'name': 'Стражи Галактики',
        'callback': 'GuardiansOfTheGalaxyPack',
        'description': (
            "— Экипировка Дракса + стиль LEGO®\n"
            "— Кирка «Клинки Дракса»\n"
            "— Рюкзак «Клинки Дракса»\n"
            "— Экипировка Грута + стиль LEGO®\n"
            "— Рюкзак «Геймпад Грута»\n"
            "— Кирка «Кулак гиганта»\n"
            "— Экипировка Мантис + стиль LEGO®\n"
            "— Рюкзак «Маленький абилиск»\n"
            "— Кирка «Клешни инсектоида»\n"
            "— Эмоция «Эффект зарг-ореха»\n"
            "— Эмоция «Танец Грута»"
        ),
        'price': 1699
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
        'name': 'Ледяные легенды',
        'callback': 'FrozenLegendsPack',
        'description': (
            "— Экипировка Ворона + стиль LEGO®\n"
            "— Рюкзак «Ледяная клетка»\n"
            "— Экипировка Рыцаря + стиль LEGO®\n"
            "— Рюкзак «Ледяной красный щит»\n"
            "— Экипировка Рейнжера + стиль LEGO®\n"
            "— Рюкзак «Ледяные крылья любви»"
        ),
        'price': 899
    },
    {
        'name': 'Гульпанк',
        'callback': 'GhoulPunkPack',
        'description': (
            "— Экипировка Пенни + стиль LEGO®\n"
            "— Рюкзак «Гробовое молчание»\n"
            "— Кирка «Зов мозгов»\n"
            "— Доступ к «Сражению с Бурей»\n"
            "— 1500 В-баксов за выполнение заданий"
        ),
        'price': 1129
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


adm = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Изменение товаров⚙️", callback_data="editproduct"), InlineKeyboardButton(text="Статистика", callback_data="statistic") ],
    [InlineKeyboardButton(text="Добавить баланс", callback_data="addbalance"), InlineKeyboardButton(text="-", callback_data="none"), ],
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
    [InlineKeyboardButton(text="Заменить позицию", callback_data= "replace_product ")],
    [InlineKeyboardButton(text="В главное меню", callback_data= "back"), InlineKeyboardButton(text="В админ панель", callback_data= "admin_panel")]
])
vbucksvsbundles = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="V-bucks", callback_data="addproduct:vbucks"),
        InlineKeyboardButton(text="Bundles", callback_data="addproduct:bundles")
    ]
])



contacts = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="📢 Телеграм канал", url="https://t.me/Fortbucks_shop")],
    [InlineKeyboardButton(text="👤 Администратор №1", url="https://t.me/rainyeve"), InlineKeyboardButton(text="👤 Администратор №2", url="https://t.me/FortBucksSupport")],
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
    [InlineKeyboardButton(text="💎 В-баксы", callback_data= "v-bucks"), InlineKeyboardButton(text="🎁 Наборы", callback_data= "bundles")],
    [InlineKeyboardButton(text= "🔙 Назад", callback_data= "back")]
])

productVbucks = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🛒 Купить", callback_data= "buy")],
    [InlineKeyboardButton(text= "🔙 Назад", callback_data= "v-bucks")]
])
productBundles = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🛒 Купить", callback_data= "buy")],
    [InlineKeyboardButton(text= "🔙 Назад", callback_data= "bundles")]
])
buyProduct = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="✅ Оплатить ✅", callback_data= "pay")],
    [InlineKeyboardButton(text= "🔙 Назад", callback_data= "back")]
])
notpay = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="В профиль", callback_data= "profile")],
])

async def BulderKeyboards(list, callback, adjust):
    keyboard = InlineKeyboardBuilder()
    for l in list:
        if l['name'] == "Отряд Fortnite" or l['name'] == "Боевой пропуск":
            keyboard.add(InlineKeyboardButton(text=f"{l['name']} | {l['price']}₽", callback_data=l['callback']))
        else:
            keyboard.add(InlineKeyboardButton(text=f"{l['name']}", callback_data=l['callback']))
    keyboard.add(InlineKeyboardButton(text="🔙 Назад", callback_data=callback))
    return keyboard.adjust(adjust).as_markup()