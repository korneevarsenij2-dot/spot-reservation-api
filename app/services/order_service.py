from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload




from app.core.logger import logger
from app.models import Cart, CartItem, Order, OrderItem, Product, User



async def create_order(
    db: AsyncSession,
    current_user: User,
) -> Order:
    try:
        cart_result = await db.execute(
            select(Cart)
            .options(selectinload(Cart.items))
            .where(Cart.user_id == current_user.id)
        )
        cart = cart_result.scalar_one_or_none()

        if  cart is None or not cart.items:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="корзина пуста")

        order = Order(
            user_id=current_user.id,
            total_price=0,
            status="Pending",
        )

        db.add(order)
        await db.flush()

        total_price = 0

        for cart_item in list(cart.items):
            product_result = await db.execute(
                select(Product)
                .where(Product.id == cart_item.product_id)
                .with_for_update()
            )
            product = product_result.scalar_one_or_none()

            if product is None:
                logger.warning(f"Товар не найден: {cart_item.product_id}")
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                    detail="товар не найден"
                )

            if product.stock < cart_item.quantity:
                logger.warning(f"Недостаточно товара {product.name}: запрошено {cart_item.quantity}, доступно {product.stock}")
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, 
                                    detail=(f"Недостаточно товара {product.name}"
                                            f"Осталось {product.stock}"
                                    )
                )
            item_total = product.price * cart_item.quantity
            total_price += item_total

            order_item = OrderItem(
                order_id=order.id,
                product_id=product.id,
                quantity=cart_item.quantity,
                init_price=product.price
            )
            db.add(order_item)

            product.stock -= cart_item.quantity

            await db.delete(cart_item)

            order.total_price = total_price

            await db.commit()

            order_result = await db.execute(
                select(Order)
                .options(selectinload(Order.items))
                .where(
                    Order.id == order.id,
                    Order.user_id == current_user.id,
                )
            )
            created_order = order_result.scalar_one_or_none()

            
            logger.info(f"Заказ создан: {created_order.id} для юзера {current_user.id}")
            return created_order
    except HTTPException:
        await db.rollback()
        raise 
    except Exception:
        await db.rollback()
        raise
