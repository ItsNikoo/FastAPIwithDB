from fastapi import HTTPException
from sqlalchemy import select

from app.models import ProductModel, CategoryModel
from app.schemas import ProductAddSchema, CategoryAddSchema
from app.setup import SessionDep


# Сервисы для работы с продуктами
async def create_product(data: ProductAddSchema, session: SessionDep):
    query = select(CategoryModel).where(CategoryModel.id == data.category_id)
    result = await session.execute(query)
    category = result.scalar_one_or_none()
    if category is None:
        raise HTTPException(status_code=404, detail="Категория не найдена")
    new_product = ProductModel(
        name=data.name,
        description=data.description,
        unit=data.unit,
        sku=data.sku,
        category_id=data.category_id
    )
    session.add(new_product)
    await session.commit()
    return new_product


async def get_products(session: SessionDep):
    query = select(ProductModel)
    result = await session.execute(query)
    products = result.scalars().all()
    return products


# Сервисы для работы с категориями

async def create_category(data: CategoryAddSchema, session: SessionDep):
    new_category = CategoryModel(
        name=data.name
    )
    session.add(new_category)
    await session.commit()
    return new_category


async def get_categories(session: SessionDep):
    query = select(CategoryModel)
    result = await session.execute(query)
    categories = result.scalars().all()
    return categories
