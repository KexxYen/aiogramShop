from sqlalchemy import Integer, Text, Numeric, TIMESTAMP, func, String, BigInteger, ForeignKey, Enum, Boolean, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.ext.asyncio import AsyncAttrs, async_sessionmaker, create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from config import POSTGRESQL_URL


engine = create_async_engine(
    POSTGRESQL_URL,
    pool_size=10,  
    max_overflow=10,
    echo=False
)

async_session = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

STATUS_ENUM = Enum("pending", "completed", "failed", name="status_enum")
REWARD_TYPE_ENUM = Enum("balance", "product", "custom_reward", name="reward_type_enum")

class Base(AsyncAttrs, DeclarativeBase):
    pass


# Модель админов
class Admin(Base):
    __tablename__ = "admin"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False, index=True)
    role: Mapped[str] = mapped_column(String(50), nullable=False)

    offers = relationship("Offer", back_populates="admin")
    chats = relationship("ChatSession", back_populates="admin")

# Модель пользователей
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False, index=True)
    tg_username: Mapped[str] = mapped_column(Text, nullable=True)
    balance: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False, default=0.00)
    ref_id: Mapped[int] = mapped_column(Integer, nullable=True)
    created_at: Mapped[str] = mapped_column(TIMESTAMP, server_default=func.now(), nullable=False)

    payments = relationship("Payment", back_populates="user")
    offers = relationship("Offer", back_populates="user")
    promo_code_usages = relationship("PromoCodeUsage", back_populates="user")
    bans = relationship("UserBan", back_populates="user")

    chats = relationship("ChatSession", back_populates="user")

# Модель платежей
class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.tg_id"), nullable=False, index=True)
    amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    recipient_bank: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(STATUS_ENUM, nullable=False)
    provider_bill_id: Mapped[str | None] = mapped_column(String(128), nullable=True, unique=True, index=True)
    created_at: Mapped[str] = mapped_column(TIMESTAMP, server_default=func.now(), nullable=False)
    updated_at: Mapped[str] = mapped_column(TIMESTAMP, server_default=func.now(), onupdate=func.now(), nullable=False)

    user = relationship("User", back_populates="payments", foreign_keys=[tg_id])

# Модель продуктов
class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(Text, nullable=False)
    price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    callback: Mapped[str] = mapped_column(Text, nullable=False)
    image_url: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[str] = mapped_column(TIMESTAMP, server_default=func.now(), nullable=False)


# Модель предложений (заказов)
class Offer(Base):
    __tablename__ = "offers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_number: Mapped[str] =mapped_column(Text,unique=True, nullable=False)
    tg_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.tg_id"), nullable=False, index=True)
    product_callback: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Enum("pending", "completed", "cancelled", name="status_enum"), nullable=False)
    admin_tg_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("admin.tg_id"), nullable=True)
    last_click_at: Mapped[str] = mapped_column(TIMESTAMP, nullable=True)
    created_at: Mapped[str] = mapped_column(TIMESTAMP, server_default=func.now(), nullable=False)
    completed_at: Mapped[str] = mapped_column(TIMESTAMP, nullable=True)

    user = relationship("User", back_populates="offers")
    admin = relationship("Admin", back_populates="offers", foreign_keys=[admin_tg_id])
    chats = relationship("ChatSession", back_populates="offer")

class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    admin_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("admin.tg_id"), nullable=False)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.tg_id"), nullable=False)
    order_number: Mapped[str] = mapped_column(Text, ForeignKey("offers.order_number"), nullable=False)
    created_at: Mapped[int] = mapped_column(TIMESTAMP, server_default=func.now(), nullable=False)

    user = relationship("User", back_populates="chats")
    admin = relationship("Admin", back_populates="chats")
    offer = relationship("Offer", back_populates= "chats")

# Модель промокодов
class PromoCode(Base):
    __tablename__ = "promo_codes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    discount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=True)
    reward_type: Mapped[str] = mapped_column(REWARD_TYPE_ENUM, nullable=False)  # Теперь ENUM с именем!
    product_id: Mapped[int] = mapped_column(Integer, ForeignKey("products.id"), nullable=True)
    usage_limit: Mapped[int] = mapped_column(Integer, nullable=True)
    used_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    expires_at: Mapped[str] = mapped_column(TIMESTAMP, nullable=True)
    created_at: Mapped[str] = mapped_column(TIMESTAMP, server_default=func.now(), nullable=False)

    usages = relationship("PromoCodeUsage", back_populates="promo_code")

# Модель использования промокодов
class PromoCodeUsage(Base):
    __tablename__ = "promo_code_usages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)  # ОБЯЗАТЕЛЬНО!
    user_tg_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.tg_id"), nullable=False, index=True)
    promo_code_id: Mapped[int] = mapped_column(Integer, ForeignKey("promo_codes.id"), nullable=False, index=True)
    used_at: Mapped[str] = mapped_column(TIMESTAMP, server_default=func.now(), nullable=False)

    user = relationship("User", back_populates="promo_code_usages")
    promo_code = relationship("PromoCode", back_populates="usages")


# Модель банов пользователей
class UserBan(Base):
    __tablename__ = "user_bans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.tg_id"), nullable=False, unique=True, index=True)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    banned_at: Mapped[str] = mapped_column(TIMESTAMP, server_default=func.now(), nullable=False)
    expires_at: Mapped[str] = mapped_column(TIMESTAMP, nullable=True)

    user = relationship("User", back_populates="bans", foreign_keys=[tg_id])


# Функция для создания таблиц
async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.execute(text(
            "ALTER TABLE payments ADD COLUMN IF NOT EXISTS provider_bill_id VARCHAR(128)"
        ))
        await conn.execute(text(
            "CREATE UNIQUE INDEX IF NOT EXISTS ix_payments_provider_bill_id "
            "ON payments (provider_bill_id)"
        ))
