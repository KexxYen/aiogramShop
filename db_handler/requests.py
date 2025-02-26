from db_handler.models import async_session
from db_handler.models import User, Product, Admin, Payment
from sqlalchemy import select, delete
from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from datetime import datetime, timedelta
from pytz import timezone

async def add_user(tgId, tgUsername):
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tgId, User.tg_username == tgUsername))
        if not user:
            session.add(User(tg_id=tgId,tg_username=tgUsername))
            await session.commit()

async def add_product(category, name, callback, description, image_url, price):
    async with async_session() as session:
            session.add(
                Product(category=category,
                        name=name,
                        callback=callback,
                        description=description,
                        image_url=image_url,
                        price=price))
            await session.commit()

async def get_products(argument, option):

    if not hasattr(Product, argument):
        raise ValueError(f"Некорректный аргумент для фильтрации: {argument}")

    async with async_session() as session:
        stmt = (
            select(
                Product.id, Product.category, Product.name, Product.callback,
                Product.description, Product.image_url, Product.price
            )
            .where(getattr(Product, argument) == option)
            .order_by(Product.id)
        )
        result = await session.execute(stmt)
        return result.mappings().all()

async def delete_products(argument, option):
    async with async_session() as session:
        result = await session.execute(
            delete(Product).where(getattr(Product, argument) == option)
        )
        await session.commit()

async def get_all_users():
    usersList = []
    async with async_session() as session:
        result = await session.execute(select(User))
        users = result.scalars().all() 

        for user in users:
            usersList.append(f"ID: {user.id}, TG ID: {user.tg_id}, Username: {user.tg_username}, Registered At: {user.created_at}")
    
    return usersList

async def get_col_users():

    async with async_session() as session:
        result = await session.execute(select(func.count(User.id)))
        col = result.scalar()  

    return col

async def get_new_users():
    # Установим московский часовой пояс
    moscow_tz = timezone('Europe/Moscow')
    current_time = datetime.now(moscow_tz)  # Текущее время в московском часовом поясе
    
    # Создаём интервалы времени в московском часовом поясе
    time_intervals = {
        "last_1_hour": (current_time - timedelta(hours=1)).replace(tzinfo=None),
        "last_6_hours": (current_time - timedelta(hours=6)).replace(tzinfo=None),
        "last_24_hours": (current_time - timedelta(hours=24)).replace(tzinfo=None),
        "last_7_days": (current_time - timedelta(days=7)).replace(tzinfo=None),
        "last_30_days": (current_time - timedelta(days=30)).replace(tzinfo=None),
    }

    results = {}

    async with async_session() as session:
        for interval_name, interval_start in time_intervals.items():
            result = await session.execute(
                select(func.count(User.id)).where(User.created_at >= interval_start)
            )
            results[interval_name] = result.scalar()

    return results


async def get_adminsLIST():
    adminList = []
    async with async_session() as session:

        result = await session.execute(select(Admin))
        admins = result.scalars().all() 

        for admin in admins:
            adminList.append(f"ID: {admin.id}, TG_ID: {admin.tg_id}, ROLE: {admin.role}")
    
    return adminList

async def get_adminsIDS():
    adminList = []
    async with async_session() as session:

        result = await session.execute(select(Admin))
        admins = result.scalars().all() 

        for admin in admins:
            adminList.append(admin.tg_id)
    
    return adminList

async def add_admin_id(tg_id: int, role: str):
    async with async_session() as session:

        async with session.begin():
            new_admin = Admin(tg_id=tg_id, role=role)
            session.add(new_admin)

        await session.commit()


async def get_balance(tgID):
    async with async_session() as session:
        result = await session.execute(select(User.balance).where(User.tg_id == tgID))
        balance = result.scalar()
        return balance
    
async def add_balance(tgID, sum):
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tgID))
        if user:
            user.balance += sum
            session.add(user)
            await session.commit()

async def min_balance(tgID, sum):
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tgID))
        if user:
            user.balance -= sum
            session.add(user)
            await session.commit()


async def is_user(tgID):
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tgID))
        return user is not None
    
async def add_payment(tg_id: int, amount: float, status: str = "pending") -> Optional[int]:
    async with async_session() as session:
        try:
            new_payment = Payment(
                tg_id=tg_id,
                amount=amount,
                status=status
            )
            session.add(new_payment)
            await session.commit()
            await session.refresh(new_payment)
            print(f"Платеж на сумму {amount} для пользователя {tg_id} успешно добавлен с ID {new_payment.id}.")
            return new_payment.id
        except Exception as e:
            await session.rollback()
            print(f"Ошибка при добавлении платежа: {e}")
            return None

async def update_payment_status(payment_id: int, new_status: str):
    async with async_session() as session:
        async with session.begin():
            payment = await session.scalar(select(Payment).where(Payment.id == payment_id))
            
            if payment:
                payment.status = new_status
                payment.updated_at = func.now()
                session.add(payment) 
                await session.commit()
                print(f"Статус платежа с ID {payment_id} обновлён на {new_status}.")
            else:
                print(f"Платёж с ID {payment_id} не найден.")

async def get_payment_status(payment_id: int):
    async with async_session() as session:
        result = await session.execute(select(Payment.status).where(Payment.id == payment_id))
        status = result.scalar()
        if status:
            return status
        else:
            print(f"Платеж с ID {payment_id} не найден.")
            return None