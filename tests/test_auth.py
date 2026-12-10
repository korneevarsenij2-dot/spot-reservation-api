from fastapi import status
from httpx import AsyncClient


async def test_register_and_login(client: AsyncClient):
    response = await client.post(
        "/auth/register",
        json = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "strongpassword123",
        }
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["username"] == "testuser"
    assert "id" in data

    response = await client.post(
        "/auth/login",
        json = {
            "email": "test@example.com",
            "password": "strongpassword123",
        }
    )
    assert response.status_code == status.HTTP_200_OK
    token_data = response.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"



async def test_get_me(client: AsyncClient):
    await client.post(
        "/auth/register",
        json={
            "username": "meuser",
            "email": "me@example.com",
            "password": "strongpassword123",
        }
    )

    login_response = await client.post(
        "/auth/login",
        json={
            "email": "me@example.com",
            "password": "strongpassword123",
        }
    )
    token = login_response.json()["access_token"]

    response = await client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["username"] == "meuser"
    assert data["email"] == "me@example.com"
    assert "id" in data
