# Spot Reservation API

Асинхронный REST API для системы бронирования мест на базе FastAPI.

 ##  Стек технологий

Язык: Python 3.11

Фреймворк: FastAPI (асинхронный)

База данных: PostgreSQL + SQLAlchemy 2.0 (AsyncSession) + asyncpg

Миграции: Alembic

Безопасность: JWT (JSON Web Tokens), Passlib (bcrypt)

Фоновые задачи: Telegram Bot Notifications

Тестирование: Pytest + Pytest-AsyncIO + HTTPX (SQLite in-memory для тестов)

Контейнеризация: Docker & Docker Compose

CI/CD: GitHub Actions

## Ключевые архитектурные решения

Пессимистическая блокировка (with_for_update): защита от состояния гонки и двойного бронирования одного места при одновременных запросах.

Семантика REST API: использование корректных HTTP-статусов (201 Created, 409 Conflict, 401 Unauthorized, 404 Not Found, 422 Unprocessable Entity).

Слоистая архитектура: роутеры отвечают только за HTTP-слой, бизнес-логика вынесена в app/services/ (order, cart, product, auth).

Логирование: настроено через стандартный модуль logging (логи в консоль с датой, временем и уровнем).

Асинхронность: полностью асинхронная работа с БД и HTTP-запросами.

Автотесты: покрытие ключевых сценариев (регистрация, логин, получение профиля) с подменой БД на SQLite в памяти.

📁 Структура проекта

app/
├── core/          # Конфиг, БД, безопасность, логирование, зависимости
├── models/        # SQLAlchemy модели
├── routers/       # HTTP-эндпоинты (auth, products, cart, orders)
├── schemas/       # Pydantic-схемы
├── services/      # Бизнес-логика (auth, cart, orders, products, tasks)
└── main.py        # Точка входа
tests/             # Pytest автотесты
alembic/           # Миграции БД
 
## Запуск локально
1. Клонируйте репозиторий:‌
git clone https://github.com/korneevarsenij2-dot/spot-reservation-api.git
cd spot-reservation-api
‌
2. Создайте и активируйте виртуальное окружение:‌
python3.11 -m venv .venv
source .venv/bin/activate
‌
3. Установите зависимости:‌
pip install -r requirements.txt
‌
4. Создайте файл .env (пример в .env.example) и укажите:‌
• DATABASE_URL
• SECRET_KEY
• ALGORITHM
• ACCESS_TOKEN_EXPIRE_MINUTES‌
5. Поднимите контейнеры с БД:‌
docker-compose up -d
‌
6. Примените миграции:‌
alembic upgrade head
‌
7. Запустите сервер:‌
uvicorn app.main:app --reload
 
API будет доступно по адресу: http://127.0.0.1:8000/docs
 
## Запуск тестов
python -m pytest -v
 
Для тестов используется изолированная SQLite-база в оперативной памяти, чтобы не затрагивать реальную БД.
 
## CI/CD
 
При каждом push в ветку main автоматически запускаются тесты через GitHub Actions. Результат можно увидеть во вкладке Actions. 
 
Проект находится в активной разработке. В планах: расширение тестового покрытия (корзина, заказы) и добавление кэширования Redis.

