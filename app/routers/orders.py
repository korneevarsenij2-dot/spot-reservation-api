from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload


from app.core.logger import logger
from app.services.tasks import send_order_confirmation_email
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models import Order,User
from app.schemas import OrderResponse
from app.services.order_service import create_order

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
    order = await create_order(db, current_user)

    background_tasks.add_task(
        send_order_confirmation_email,
        email=current_user.email,
        order_id=order.id
    )

    return order
  
     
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
            Order.user_id == current_user.id,
        )
    )

    order = result.scalar_one_or_none()

    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Заказ не найден",
        )
    logger.info(f"Получение информации о заказе: {order_id}")
    return order


            

    