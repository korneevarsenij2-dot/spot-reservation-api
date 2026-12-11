from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logger import logger
from app.core.dependencies import get_current_user
from app.core.database import get_db
from app.models import User
from app.schemas import (
    TokenResponse,
    UserCreate,
    UserLogin,
    UserResponse,
)
from app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)

router = APIRouter(
    prefix="/auth",
    tags=["Auth"],
)
@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    data: UserCreate,
    db: AsyncSession = Depends(get_db),
):
    logger.info(f"Попытка регистрации: {data.email}")
    result = await db.execute(
        select(User).where(
            or_(
                User.email == data.email,
                User.username == data.username,
            )
        )
    )
    existing_user = result.scalar_one_or_none()

    if existing_user is not None:
        logger.warning(f"Отказ в регистрации: {data.email} уже занят")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="email или username уже заняты",
        )
    user = User(
        username=data.username,
        email=data.email,
        hashed_password=hash_password(data.password),
    )

    db.add(user)
    await db.commit()
    await db.refresh(user)

    logger.info(f"Успешная регистрация: {data.email} (ID: {user.id})")
    return user

@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
)
async def login(
    data: UserLogin,
    db: AsyncSession = Depends(get_db),
):
    logger.info(f"Попытка входа: {data.email}")
    result = await db.execute(
        select(User).where(User.email == data.email)
    )
    user = result.scalar_one_or_none()

    if user is None or not verify_password(
        data.password,
        user.hashed_password,
    ):
        logger.warning(f"Отказ в входе: {data.email} - неверный email или пароль")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid email or password",
        )
    access_token = create_access_token(str(user.id))
    logger.info(f"Успешный вход: {data.email} (ID: {user.id})")

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
    )

@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
)
async def read_users_me(
    current_user: User = Depends(get_current_user)
):
    return current_user
