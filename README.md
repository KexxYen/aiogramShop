# Fortnite Shop

Небольшой магазин Fortnite в Telegram. Покупатель выбирает товар и оформляет заказ в боте, администратор ведёт каталог и помогает с заказами там же.

В проекте есть каталог V-баксов и наборов, профиль с балансом, PostgreSQL, ручное пополнение и интеграция с PayPalych.

Путь заказа простой: каталог → заказ → переписка с администратором → готово.

## Запустить

Нужен Docker с Docker Compose. Создай `.env` на основе примера:

```bash
cp .env.example .env
```

В PowerShell вместо этого:

```powershell
Copy-Item .env.example .env
```

Заполни `TOKEN`, `CHANNEL_ID` и `ADMIN_IDS`. Для нескольких администраторов укажи Telegram ID через запятую. Затем:

```bash
docker compose up --build -d
```

После запуска каталог будет пустым. Открой бота и отправь `/admin`, чтобы добавить товары. Посмотреть логи можно командой:

```bash
docker compose logs -f bot
```

Остановить контейнеры:

```bash
docker compose down
```

Данные PostgreSQL и изображения сохраняются в Docker volumes. `docker compose down -v` удалит эти данные.

## Оплата

PayPalych подключается через `PAYPALYCH_API_KEY` и `PAYPALYCH_SHOP_ID`. Если оставить их пустыми, можно запустить бота без этой интеграции. Если платёжный сервис выдал отдельный токен подписи уведомлений, укажи его в `PAYPALYCH_SIGNATURE_TOKEN`.

Для ручного перевода задай `CARD_NUMBER`, `CARD_NAME` и `CARD_BANK`; без них способ оплаты картой не показывается.

Сервер уведомлений PayPalych запускается на порту `8000`, путь — `/postback`. Порт на VPS можно изменить через `POSTBACK_PORT`. В настройках платёжного сервиса укажи доступный снаружи адрес своего VPS и порт. Доменное имя проекту не требуется.

## Запуск без Docker

Нужны Python 3.10+ и PostgreSQL. Создай и активируй виртуальное окружение:

```bash
python -m venv .venv
```

В Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

В Linux или macOS:

```bash
source .venv/bin/activate
```

Затем установи зависимости:

```bash
pip install -r requirements.txt
```

Запусти бота:

```bash
python main.py
```

Во втором терминале:

```bash
python -m handlers.postback
```

Локально `POSTGRESQL_URL` должен указывать на установленный PostgreSQL, например `postgresql+asyncpg://user:password@localhost:5432/database_name`.

Секреты и реальные платёжные реквизиты храни в `.env`. Этот файл не добавляется в Git.
