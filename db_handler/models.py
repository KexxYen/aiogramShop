from sqlalchemy import BigInteger, Text, Numeric, TIMESTAMP, func, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.ext.asyncio import AsyncAttrs, async_sessionmaker, create_async_engine, AsyncSession
from sqlalchemy import Float
from sqlalchemy import Numeric
from sqlalchemy.orm import sessionmaker
import os

from dotenv import load_dotenv
load_dotenv()

engine = create_async_engine(
    "postgresql+asyncpg://admin_user:REDACTED@147.45.159.80:5432/fortbucksdb",
    pool_size=10,  # Указываем размер пула
    max_overflow=5,  # Максимальное количество дополнительных соединений
    echo=False
)

# Создаём фабрику сессий
async_session = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Базовый класс
class Base(AsyncAttrs, DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    tg_username: Mapped[str] = mapped_column(Text, nullable=True)
    created_at: Mapped[str] = mapped_column(TIMESTAMP, server_default=func.now(), nullable=False)
    balance: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False, default=0.00)


class Admin(Base):
    __tablename__ = "admin"

    id: Mapped[int] = mapped_column(primary_key=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    role: Mapped[str] = mapped_column(String, nullable=False)

class Payment(Base):
    __tablename__ = "payment"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, nullable=False)  
    amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)  
    status: Mapped[str] = mapped_column(String, nullable=False)  
    created_at: Mapped[str] = mapped_column(TIMESTAMP, server_default=func.now(), nullable=False) 
    updated_at: Mapped[str] = mapped_column(TIMESTAMP, server_default=func.now(), onupdate=func.now(), nullable=False)


class Product(Base):
    __tablename__ = "products"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    category: Mapped[str] = mapped_column(Text,nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    callback: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    image_url: Mapped[str] = mapped_column(Text, nullable=False)
    price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    created_at: Mapped[str] = mapped_column(TIMESTAMP, server_default=func.now(), nullable=False)


# class Purchase(Base):
#     pass


async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

