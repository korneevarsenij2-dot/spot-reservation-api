

from fastapi import  Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logger import logger
from app.models import Cart, CartItem, Product, User




async def add_cart_item(
    db: AsyncSession,
    current_user: User,
    data, #CartItemCreate
) -> CartItem:
    product = await db.get(Product, data.product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="товар не найден",
        )
    cart_result = await db.execute(select(Cart).where(
        Cart.user_id == current_user.id))
    cart = cart_result.scalar_one_or_none()

    if cart is None:
        cart = Cart(user_id=current_user.id)
        db.add(cart)
        await db.flush()

    item_result = await db.execute(select(CartItem).where(
        CartItem.cart_id == cart.id,
        CartItem.product_id == product.id,
    )
    )
    cart_item = item_result.scalar_one_or_none()

    if cart_item is None:
        cart_item = CartItem(
            cart_id=cart.id,
            product_id=product.id,
            quantity=data.quantity,
        )
        db.add(cart_item)
    else:
        cart_item.quantity += data.quantity

        await db.commit()
        await db.refresh(cart_item)

        logger.info(f"Юзер {current_user.id} добавил товар {product.name} в корзину")
        return cart_item



async def update_cart_item(
    db: AsyncSession,
    current_user: User,
    item_id: int,
    quantity: int,
) -> CartItem:
    result = await db.execute(select(CartItem)
                              .join(Cart, CartItem.cart_id == Cart.id)
                              .where(
                                  CartItem.id == item_id,
                                  Cart.user_id == current_user.id,
                              )
    )
    cart_item = result.scalar_one_or_none()

    if cart_item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Позиция в корзине не найдена",
        )
    cart_item.quantity = quantity
    await db.commit()
    await db.refresh(cart_item)

    logger.info(f"Юзер {current_user.id} обновил количество товара {cart_item.id} в корзине")
    return cart_item

