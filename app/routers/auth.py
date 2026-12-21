from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession


from app.core.dependencies import get_current_user
from app.core.database import get_db
from app.models import User
from app.schemas import (TokenResponse, UserCreate, UserLogin,UserResponse)
from app.services import auth_service
    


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
    user = await auth_service.register(db, data)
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
  access_token = await auth_service.login(db, data)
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
