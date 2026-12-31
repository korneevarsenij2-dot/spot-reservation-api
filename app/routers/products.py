from typing import Optional
from sqlalchemy import select
from fastapi import APIRouter,  Depends, status, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.redis import redis_client
import json
from app.core.logger import logger
from app.core.database import get_db
from app.models import Product, User
from app.schemas import ProductCreate, ProductResponse, ProductUpdate
from app.core.dependencies import get_current_admin
from app.services import product_service

router = APIRouter(prefix="/products", tags=["Products"])

@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_product(
    product_data: ProductCreate,
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    product = await product_service.create_product(db, product_data)
    return product

@router.get(
    "",
    response_model=list[ProductResponse],
)
async def get_products(
    min_price: Optional[int] = Query(default=None, ge=1),
    max_price: Optional[int] = Query(default=None, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    cache_key = f"products:{min_price}:{max_price}:{limit}:{offset}"
    try:
     cached = await redis_client.get(cache_key)
     if cached:
        return json.loads(cached)
    except Exception:
     pass

    query = select(Product)

    if min_price is not None:
        query = query.where(Product.price >= min_price)

    if max_price is not None:
        query = query.where(Product.price <= max_price)

    query = ( 
        query
        .order_by(Product.id)
        .limit(limit)
        .offset(offset)
    )

    result = await db.execute(query)
    products = result.scalars().all()

    # Cache the result
    await redis_client.set(cache_key, json.dumps([product.dict() for product in products]), ex=60)

    return products


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Товар не найден",
        )
    return product


@router.patch(
    "/{product_id}",
    response_model=ProductResponse,
)
async def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
   product = await product_service.update_product(db, product_id, product_data)
   return product


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_product(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
) -> None:
    await product_service.delete_product(db, product_id)
    return None
    

