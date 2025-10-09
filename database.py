from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from typing import Annotated
from fastapi import Depends

# Database engine and session configuration
engine = create_async_engine('sqlite+aiosqlite:///warehouse.db')
new_session = async_sessionmaker(engine, expire_on_commit=False)


async def get_session():
    """Dependency to get database session"""
    async with new_session() as session:
        yield session


# Type annotation for session dependency
SessionDep = Annotated[AsyncSession, Depends(get_session)]


class Base(DeclarativeBase):
    """Base class for all database models"""
    pass


async def setup_database():
    """Initialize database tables"""
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)
    return {'status': 'Success'}