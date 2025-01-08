from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

point = [
        {'name': '1000 В-баксов', 'callback': '1000VBucks', 'price': 890},
        {'name': '🔥2000 В-баксов🔥', 'callback': '2000VBucks', 'price': 1590},
        {'name': '2800 В-баксов', 'callback': '2800VBucks', 'price': 1990},
        {'name': '5000 В-баксов', 'callback': '5000VBucks', 'price': 2990},
        {'name': '7800 В-баксов', 'callback': '7800VBucks', 'price': 3990},
        {'name': '13500 В-баксов', 'callback': '13500VBucks', 'price': 7990},
        {'name': '27000 В-баксов', 'callback': '27000VBucks', 'price': 14490}
        ]
bundles = [
        {'name': 'Отряд Fortnite', 'callback': 'FortniteCrew','price': 859},
        {'name': 'Боевой пропуск', 'callback': 'GhoulPunkPack','price': 679},
        {'name': 'Кто смеётся последним', 'callback': 'TheLastLaughBundle','price': 2479},
        {'name': 'Вечное странствие ', 'callback': 'InfiniteDriftPack','price': 1199},
        {'name': 'Стражи Галактики', 'callback': 'GuardiansOfTheGalaxyPack','price': 1699},
        {'name': 'Охота на вампиров', 'callback': 'LetsHuntVampiresQuestPack','price': 959},
        {'name': 'Зловещий курьер', 'callback': 'UntaskdCourierPack','price': 1249},
        {'name': 'Ледяные легенды', 'callback': 'FrozenLegendsPack','price': 899},
        {'name': 'Гульпанк', 'callback': 'GhoulPunkPack','price': 1149},
        {'name': 'Кошмарный рык', 'callback': 'GhoulPunkPack','price': 349},
        ]

main = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Магазин", callback_data="shop"), InlineKeyboardButton(text="Профиль",callback_data="profile")],
    [InlineKeyboardButton(text="Поддержка", callback_data="contacts"), InlineKeyboardButton(text="Отзывы", url="https://t.me/fortbucks_reviews")],
    [InlineKeyboardButton(text="Гарантии", url="https://telegra.ph/Garantii-01-06-5")],  
])
adm = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Изменение товаров⚙️", callback_data="editproduct"), InlineKeyboardButton(text="Статистика", callback_data="statistic"), ],
    [InlineKeyboardButton(text="назад",callback_data="back")],
])

contacts = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Телеграм канал", url="https://t.me/Fortbucks_shop")],
    [InlineKeyboardButton(text="Администратор №1", url="https://t.me/rainyeve"), InlineKeyboardButton(text="Администратор №2", url="https://t.me/Anonzzzz")],
    [InlineKeyboardButton(text= "Назад", callback_data= "back")]
])

profile = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Пополнить баланс", callback_data="balance")],
    [InlineKeyboardButton(text= "Назад", callback_data= "back")]
])

shop = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Fortnite", callback_data= "fortnite")],
    [InlineKeyboardButton(text= "Назад", callback_data= "back")]
])

shopFortnite = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="В-баксы", callback_data= "v-bucks"), InlineKeyboardButton(text="Наборы", callback_data= "bundles")],
    [InlineKeyboardButton(text= "Назад", callback_data= "back")]
])

productVbucks = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Купить", callback_data= "buy")],
    [InlineKeyboardButton(text= "Назад", callback_data= "v-bucks")]
])
productBundles = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Купить", callback_data= "buy")],
    [InlineKeyboardButton(text= "Назад", callback_data= "bundles")]
])

buyDone = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="В главное меню", callback_data= "back")],

])


async def BulderKeyboards(list, callback, adjust):
    keyboard = InlineKeyboardBuilder()
    for l in list:
        if l['name'] == "Отряд Fortnite" or l['name'] == "Боевой пропуск":
            keyboard.add(InlineKeyboardButton(text=f"{l['name']} | {l['price']}₽", callback_data=l['callback']))
        else:
            keyboard.add(InlineKeyboardButton(text=f"{l['name']}", callback_data=l['callback']))
    keyboard.add(InlineKeyboardButton(text="Назад", callback_data=callback))
    return keyboard.adjust(adjust).as_markup()