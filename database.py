from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from typing import Annotated
from fastapi import Depends

# Создание engine для подключения к базе данных
engine = create_async_engine('sqlite+aiosqlite:///warehouse.db')

# Создание фабрики сессий
new_session = async_sessionmaker(engine, expire_on_commit=False)


# Функция для получения сессии БД
async def get_session():
    async with new_session() as session:
        yield session


# Тип зависимости для сессии
SessionDep = Annotated[AsyncSession, Depends(get_session)]


# Базовый класс для моделей
class Base(DeclarativeBase):
    pass
