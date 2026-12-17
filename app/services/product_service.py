from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession


from app.core.logger import logger
from app.models import Product




async def create_product(
    db: AsyncSession,
    product_data,
) -> Product:
    product = Product(**product_data.model_dump())
    db.add(product)
    await db.commit()
    await db.refresh(product)
    logger.info(f"Создание нового продукта: {product.name}")
    return product




async def update_product(
    db: AsyncSession,
    product_id: int,
    product_data,
) -> Product:
    product = await db.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="продукт не найден",
        )
    changes = product_data.model_dump(exclude_unset=True)

    if not changes:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="укажите хотя бы одно поле для изменений",
        )

    if any(value is None for value in changes.values()):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="поля товара не могут быть null",
        )

    for field, value in changes.items():
        setattr(product, field, value)

    await db.commit()
    await db.refresh(product)
    logger.info(f"Продукт обновлен: {product.name} (ID: {product.id})")
    return product




async def delete_product(
        db: AsyncSession,
        product_id: int,
) -> None:
    product = await db.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="товар не найден",
        )

    await db.delete(product)
    await db.commit()
    logger.info(f"Продукт удален: {product.name} (ID: {product.id})")
    
