import uuid
import pytest
from httpx import AsyncClient
from sqlalchemy import update

from app.models import User
from tests.conftest import TestingSessionLocal

@pytest.mark.asyncio
async def test_create_product(client: AsyncClient):
 unique_id = uuid.uuid4().hex[:8]
 username = f"admin_{unique_id}"
 email = f"admin_{unique_id}@example.com"
 password = "strongpassword123"

# 1. Регистрируем юзера
 register_response = await client.post(
    "/auth/register",
    json={
        "username": username,
        "email": email,
        "password": password,
    }
)
 assert register_response.status_code == 201

# 2. Логинимся, получаем токен
 login_response = await client.post(
    "/auth/login",
    json={
        "email": email,
        "password": password,
    }
)
 assert login_response.status_code == 200
 token = login_response.json()["access_token"]

# 3. Делаем юзера админом в тестовой БД
 async with TestingSessionLocal() as session:
    await session.execute(
        update(User)
        .where(User.email == email)
        .values(role="admin")
    )
    await session.commit()

# 4. Создаем товар
 response = await client.post(
    "/products",
    headers={"Authorization": f"Bearer {token}"},
    json={
        "name": "Test Product",
        "price": 1000,
        "stock": 10,
    }
)

# 5. Проверяем
 assert response.status_code == 201
 data = response.json()
 assert data["name"] == "Test Product"
 assert data["price"] == 1000
 assert data["stock"] == 10
 assert "id" in data