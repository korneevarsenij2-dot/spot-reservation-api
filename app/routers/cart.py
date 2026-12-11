

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logger import logger
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models import Cart, CartItem, Product, User
from app.schemas import CartItemCreate, CartItemResponse, CartResponse
from app.schemas import CartItemUpdate

router = APIRouter(
    prefix="/cart",
    tags=["Cart"],
)

@router.post(
    "/items",
    response_model=CartItemResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_cart_item(
    data: CartItemCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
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





@router.get(
    "",
    response_model=CartResponse,
)
async def get_cart(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Cart).options(
        selectinload(Cart.items)).where(
            Cart.user_id == current_user.id
        )
    )
    cart = result.scalar_one_or_none()

    if cart is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Корзина не найдена",
        )
    return cart





@router.patch(
    "/items/{item_id}",
    response_model=CartItemResponse,
)
async def update_cart_item(
    item_id: int,
    data: CartItemUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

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
    cart_item.quantity = data.quantity

    await db.commit()
    await db.refresh(cart_item)
    logger.info(f"Юзер {current_user.id} обновил количество товара {cart_item.id} в корзине")
    return cart_item





@router.delete(
    "/items{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_cart_item(
    item_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(CartItem)
                              .join(Cart, CartItem.cart_id == Cart.id)
                              .where(
                                  CartItem.id == item_id,
                                  Cart.user_id == current_user.id,
                              )
    )
    logger.info(f"Попытка удаления позиции из корзины: {item_id}")
    cart_item = result.scalar_one_or_none()

    if cart_item is None:
        logger.warning(f"{current_user.id} пытается удалить несуществующий товар {item_id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Позиция в корзине, не найдена",
        )

    await db.delete(cart_item)
    await db.commit()
    logger.info(f"Юзер {current_user.id} удалил товар {item_id} из корзины")
    return None

