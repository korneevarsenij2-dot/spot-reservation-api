from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload


from app.core.logger import logger
from app.services.tasks import send_order_confirmation_email
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models import Cart, CartItem, Order, OrderItem, Product, User
from app.schemas import OrderResponse

router = APIRouter(
    prefix="/orders",
    tags=["Orders"],
)

@router.post("",
             response_model=OrderResponse,
             status_code=status.HTTP_201_CREATED)

async def create_order(
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user), 
):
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
            user_id=current_user.user_id,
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
                                    ),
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

            background_tasks.add_task(
                send_order_confirmation_email,
                email=current_user.email,
                order_id=created_order.id
            )
            logger.info(f"Заказ создан: {created_order.id} для юзера {current_user.id}")
            return created_order
    except HTTPException:
        await db.rollback()
        raise 
    except Exception:
        await db.rollback()
        raise



@router.get(
    "",
    response_model=list[OrderResponse],
)
async def get_my_orders(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Order)
        .options(selectinload(Order.items))

        .where(Order.user_id == current_user.id)
    )

    return result.scalars().all()



@router.get(
    "/{order_id}",
    response_model=OrderResponse,
)
async def get_order_by_id(
    order_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Order)
        .options(selectinload(Order.items))

        .where(
            Order.id == order_id,
            Order.user_id == current_user,
        )
    )

    order = result.scalar_one_or_none()

    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Заказ не найден",
        )
    logger.info(f"Получение информации о заказе: {order_id}")
    return order


            

    