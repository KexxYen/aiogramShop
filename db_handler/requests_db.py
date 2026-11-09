from db_handler.models import async_session
from db_handler.models import User, Product, Admin, Payment, Offer, ChatSession
from sqlalchemy import select, delete, update
from sqlalchemy import func
from sqlalchemy.sql import and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from datetime import datetime, timedelta
from pytz import timezone
import uuid
from decimal import Decimal
from config import ADMIN_IDS

"""Пользователи табличка users"""
async def add_user(tgId, tgUsername):
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tgId))
        if not user:
            new_user = User(tg_id=tgId, tg_username=tgUsername)
            session.add(new_user)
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

async def get_user(argument, option):

    async with async_session() as session:
        result = (
            select(
                User.tg_id, User.tg_username, User.balance, User.created_at
            )
            .where(getattr(User, argument) == option)
        )
        result = await session.execute(result)
        user = result.mappings().first()
        return user if user else None

async def get_users():
    async with async_session() as session:
        users = await session.scalar(select(User))
        return users
    
async def is_user(tgID):
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tgID))
        return user is not None


async def get_col_users():
    async with async_session() as session:
        result = await session.execute(select(func.count(User.id)))
        col = result.scalar()  
    return col


async def get_new_users():

    moscow_tz = timezone('Europe/Moscow')
    current_time = datetime.now(moscow_tz)

    time_intervals = {
        "last_1_hour": (current_time - timedelta(hours=1)).replace(tzinfo=None),
        "last_6_hours": (current_time - timedelta(hours=6)).replace(tzinfo=None),
        "last_24_hours": (current_time - timedelta(hours=24)).replace(tzinfo=None),
        "last_3_days": (current_time - timedelta(days=3)).replace(tzinfo=None),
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





"""администраторы табличка admin"""
async def get_adminsIDS():
    if not ADMIN_IDS:
        return []

    adminList = []
    async with async_session() as session:

        result = await session.execute(select(Admin).where(Admin.tg_id.in_(ADMIN_IDS)))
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
            user.balance += Decimal(sum)
            session.add(user)
            await session.commit()

async def min_balance(tgID, sum):
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == tgID))
        if user:
            user.balance -= sum
            session.add(user)
            await session.commit()


"""Товары табличка products"""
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

async def delete_products(argument, option):
    async with async_session() as session:
        result = await session.execute(
            delete(Product).where(getattr(Product, argument) == option)
        )
        await session.commit()

async def get_products(argument, option):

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





"""Пополнения табличка payments"""
async def add_payment(
    tg_id: int,
    amount: float | Decimal,
    recipient_bank: str,
    status: str = "pending",
    provider_bill_id: str | None = None,
):
    async with async_session() as session:
        new_payment = Payment(
            tg_id=tg_id,
            amount=Decimal(str(amount)),
            recipient_bank=recipient_bank,
            status=status,
            provider_bill_id=provider_bill_id,
        )

        session.add(new_payment)
        await session.commit()
        await session.refresh(new_payment)

        return new_payment.id


async def ensure_admins(admin_ids: set[int]):
    if not admin_ids:
        return

    async with async_session() as session:
        async with session.begin():
            existing_ids = set(await session.scalars(
                select(Admin.tg_id).where(Admin.tg_id.in_(admin_ids))
            ))
            session.add_all(
                Admin(tg_id=admin_id, role="admin")
                for admin_id in admin_ids - existing_ids
            )


async def complete_paypalych_payment(provider_bill_id: str, amount: Decimal):
    async with async_session() as session:
        async with session.begin():
            payment = await session.scalar(
                select(Payment)
                .where(Payment.provider_bill_id == provider_bill_id)
                .with_for_update()
            )
            if payment is None:
                return "not_found", None
            if payment.status == "completed":
                return "already_completed", payment.tg_id
            if payment.status != "pending":
                return "not_pending", payment.tg_id
            if Decimal(payment.amount) != amount:
                return "amount_mismatch", payment.tg_id

            user = await session.scalar(
                select(User).where(User.tg_id == payment.tg_id).with_for_update()
            )
            if user is None:
                return "user_not_found", payment.tg_id

            payment.status = "completed"
            user.balance = Decimal(user.balance) + amount
            return "completed", user.tg_id


async def fail_paypalych_payment(provider_bill_id: str):
    async with async_session() as session:
        async with session.begin():
            payment = await session.scalar(
                select(Payment)
                .where(Payment.provider_bill_id == provider_bill_id)
                .with_for_update()
            )
            if payment is None:
                return "not_found"
            if payment.status == "pending":
                payment.status = "failed"
                return "failed"
            return payment.status


async def complete_manual_payment(payment_id: int):
    async with async_session() as session:
        async with session.begin():
            payment = await session.scalar(
                select(Payment).where(Payment.id == payment_id).with_for_update()
            )
            if payment is None:
                return "not_found", None, None
            if payment.status != "pending":
                return payment.status, payment.tg_id, Decimal(payment.amount)

            user = await session.scalar(
                select(User).where(User.tg_id == payment.tg_id).with_for_update()
            )
            if user is None:
                return "user_not_found", payment.tg_id, Decimal(payment.amount)

            payment.status = "completed"
            user.balance = Decimal(user.balance) + Decimal(payment.amount)
            return "completed", payment.tg_id, Decimal(payment.amount)


async def reject_manual_payment(payment_id: int):
    async with async_session() as session:
        async with session.begin():
            payment = await session.scalar(
                select(Payment).where(Payment.id == payment_id).with_for_update()
            )
            if payment is None:
                return "not_found", None, None
            if payment.status != "pending":
                return payment.status, payment.tg_id, Decimal(payment.amount)

            payment.status = "failed"
            return "failed", payment.tg_id, Decimal(payment.amount)


async def update_payment_status(payment_id, new_status):
    async with async_session() as session:
        async with session.begin():
            payment = await session.scalar(select(Payment).where(Payment.id == payment_id))
            
            if payment:
                payment.status = new_status
                payment.updated_at = func.now()
                session.add(payment) 
                await session.commit()
            else:
                pass

async def get_payment_status(payment_id):
    async with async_session() as session:
        result = await session.execute(select(Payment.status).where(Payment.id == payment_id))
        status = result.scalar()
        if status:
            return status
        else:
            return None




"""Заказы табличка offers"""
async def add_offer(user_id, product_callback, order_number, status="pending"):
    async with async_session() as session:
        now = datetime.now(timezone('Europe/Moscow'))
        new_offer = Offer(
            tg_id=user_id,
            product_callback=product_callback,
            status=status,
            order_number=order_number,
            last_click_at=func.now()
        )

        session.add(new_offer)
        await session.commit()

async def get_offers_pending():
    async with async_session() as session:
        results = (
            select(
                Offer.order_number, Offer.tg_id, Offer.product_callback, Offer.created_at
            )
            .where(Offer.status == "pending")
            .order_by(Offer.created_at)
        )
        offers = await session.execute(results)
        return offers.mappings().all()

async def get_user_offers_pending(tg_id):
    async with async_session() as session:
        results = (
            select(
                Offer.order_number, Offer.tg_id, Offer.product_callback, Offer.created_at
            )
            .where(and_(Offer.status == "pending", Offer.tg_id == tg_id))
            .order_by(Offer.created_at)
        )
        offers = await session.execute(results)
        return offers.mappings().all() if offers else None
    
async def get_offer_data(offer_num):
    async with async_session() as session:
        result = await session.execute(
            select(
                Offer.order_number, Offer.tg_id, Offer.product_callback, Offer.created_at, Offer.last_click_at
            ).where(Offer.order_number == offer_num)
        )
        return result.mappings().first()

async def update_last_click_time(order_num):
    async with async_session() as session:
        stmt = (
            update(Offer)
            .where(Offer.order_number == str(order_num))
            .values(last_click_at=func.now())
        )
        await session.execute(stmt)
        await session.commit()

async def save_chat_session(admin_id, user_id, order_num):
    async with async_session() as session:
        new_chat = ChatSession(admin_id=admin_id, user_id=user_id, order_number=order_num)
        session.add(new_chat)
        await session.commit()

async def get_chat_session(user_id: int):
    async with async_session() as session:
        result = await session.execute(
            select(ChatSession).where(
                (ChatSession.user_id == user_id) | (ChatSession.admin_id == user_id)
            )
        )
        return result.scalars().first()

async def delete_order(chat_session):
    async with async_session() as session:
        await session.execute(
            delete(ChatSession).where(ChatSession.id == chat_session.id)
        )
        await session.commit()


async def update_offer_status(order_number, new_status, admin_comlited=None):
    async with async_session() as session:
        async with session.begin():
            offer = await session.scalar(select(Offer).where(Offer.order_number == order_number))
            
            if offer:
                offer.status = new_status
                offer.admin_tg_id = admin_comlited
                offer.completed_at = func.now()
                session.add(offer) 
                await session.commit()
            else:
                pass


async def check_chat_session(offer_num):
    async with async_session() as session:
        stmt = select(ChatSession).where(ChatSession.order_number == offer_num)
        result = await session.execute(stmt)
        return result.scalar()

