from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship


from app.core.database import Base

# 1. Таблица пользователей

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        primary_key=True, index=True)
    username: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(
        String(255), nullable=False)

    role: Mapped[str] = mapped_column(
    nullable=False,
        default="user")

    cart: Mapped["Cart"] = relationship(
        back_populates="user", uselist=False)
    orders: Mapped[list["Order"]] = relationship(
        back_populates="user")

# 2. Таблица товаров

class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(
        primary_key=True, index=True)
    name: Mapped[str] = mapped_column(
        String(100), nullable=False)
    price: Mapped[int] = mapped_column(
        Integer, nullable=False)
    stock: Mapped[int] = mapped_column(
        Integer, nullable=False, default=10)


# 3. Таблица корзины

class Cart(Base):
    __tablename__ = "carts"

    id: Mapped[int] = mapped_column(
        primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False, unique=True)

    user: Mapped["User"] = relationship(
        back_populates="cart")
    items: Mapped[list["CartItem"]] = relationship(
        back_populates="cart", cascade="all, delete-orphan")

# 4. Таблица товары в корзине

class CartItem(Base):
    __tablename__ = "cart_items"

    __table_args__ = (
        UniqueConstraint("cart_id", "product_id", name="ug_cart_product"),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True, index=True)
    cart_id: Mapped[int] = mapped_column(
        ForeignKey("carts.id"), nullable=False)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"), nullable=False)
    quantity: Mapped[int] = mapped_column(
        Integer, nullable=False, default=1)

    cart: Mapped["Cart"] = relationship(
        back_populates="items")
    product: Mapped["Product"] = relationship()

# 5. Таблица заказов

class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(
        primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False)
    total_price: Mapped[int] = mapped_column(
        Integer, nullable=False)
    status: Mapped[str] = mapped_column(
        String(50), default="Pending")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow)

    user: Mapped["User"] = relationship(
        back_populates="orders")

    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
    )


class OrderItem(Base):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(
        primary_key=True, index=True)
    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id"), nullable=False)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"), nullable=False)
    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False)
    init_price: Mapped[int] = mapped_column(
        Integer,
        nullable=False)
    order: Mapped["Order"] = relationship(
        back_populates="items")
    product: Mapped["Product"] = relationship()




