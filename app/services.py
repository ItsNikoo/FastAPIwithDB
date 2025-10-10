from fastapi import HTTPException
from sqlalchemy import select, Boolean
from sqlalchemy.exc import SQLAlchemyError

from app.models import ProductModel, CategoryModel
from app.schemas import ProductAddSchema, CategoryAddSchema, CategoryUpdateSchema, ProductUpdateSchema
from app.setup import SessionDep


# Products services
# Получить все продукты
async def get_products(session: SessionDep):
    try:
        query = select(ProductModel)
        result = await session.execute(query)
        products = result.scalars().all()
        return products
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail="Ошибка базы данных")
    except:
        raise HTTPException(status_code=500, detail="Ошибка при получении продуктов")


# Получить один продукт по ID
async def get_product_by_id(product_id: int, session: SessionDep):
    try:
        product = await session.get(ProductModel, product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Продукт не найден")
        return product
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"Ошибка базы данных: {e} ")
    except:
        raise HTTPException(status_code=500, detail="Ошибка при получении продукта")


# Создать новый продукт
async def create_product(data: ProductAddSchema, session: SessionDep):
    try:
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
        await session.refresh(new_product)
        return new_product
    except HTTPException:
        raise
    except:
        raise HTTPException(status_code=500, detail="Ошибка при создании продукта")


# Удалить продукт
async def remove_product(product_id: int, session: SessionDep):
    try:
        product = await session.get(ProductModel, product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Продукт не найден")
        product_data = {
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "unit": product.unit,
            "sku": product.sku,
            "category_id": product.category_id
        }
        await session.delete(product)
        await session.commit()
        return product_data
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"Ошибка базы данных: {e} ")
    except:
        raise HTTPException(status_code=500, detail="Ошибка при удалении продукта")


# Утилита для проверки существования категории
async def checkCategory(category_id: int, session: SessionDep) -> Boolean:
    query = select(CategoryModel).where(CategoryModel.id == category_id)
    result = await session.execute(query)
    category = result.scalar_one_or_none()
    return category is not None


# Обновить продукт
async def update_product(product_id: int, data: ProductUpdateSchema, session: SessionDep):
    try:
        product = await session.get(ProductModel, product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Продукт не найден")
        if data.name is not None:
            product.name = data.name
        if data.description is not None:
            product.description = data.description
        if data.unit is not None:
            product.unit = data.unit
        if data.sku is not None:
            product.sku = data.sku
        if checkCategory(data.category_id, session):
            product.category_id = data.category_id
        await session.commit()
        await session.refresh(product)
        return product
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"Ошибка базы данных: {e} ")
    except:
        raise HTTPException(status_code=500, detail="Ошибка при обновлении продукта")


# Categories services

# Получить все категории
async def get_categories(session: SessionDep):
    try:
        query = select(CategoryModel)
        result = await session.execute(query)
        categories = result.scalars().all()
        return categories
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail="Ошибка базы данных")
    except:
        raise HTTPException(status_code=500, detail="Ошибка при получении категорий")


# Получить одну категорию по ID
async def get_category_by_id(category_id: int, session: SessionDep):
    try:
        category = await session.get(CategoryModel, category_id)
        if not category:
            raise HTTPException(status_code=404, detail="Категория не найдена")
        return category
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"Ошибка базы данных: {e} ")
    except:
        raise HTTPException(status_code=500, detail="Ошибка при получении категории")


# Создать новую категорию
async def create_category(data: CategoryAddSchema, session: SessionDep):
    try:
        new_category = CategoryModel(
            name=data.name
        )
        session.add(new_category)
        await session.commit()
        await session.refresh(new_category)
        return new_category
    except HTTPException:
        raise
    except:
        raise HTTPException(status_code=500, detail="Ошибка при создании категории")


# Удалить категорию
async def remove_category(category_id: int, session: SessionDep):
    try:
        category = await session.get(CategoryModel, category_id)
        if not category:
            raise HTTPException(status_code=404, detail="Категория не найдена")
        category_data = {
            "id": category.id,
            "name": category.name
        }
        await session.delete(category)
        await session.commit()
        return category_data
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"Ошибка базы данных: {e} ")
    except:
        raise HTTPException(status_code=500, detail="Ошибка при удалении категории")


# Обновить категорию
async def update_category(category_id: int, data: CategoryUpdateSchema, session: SessionDep):
    try:
        category = await session.get(CategoryModel, category_id)
        if not category:
            raise HTTPException(status_code=404, detail="Категория не найдена")
        if data.name is not None:
            category.name = data.name

        await session.commit()
        await session.refresh(category)
        return category
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"Ошибка базы данных: {e} ")
    except:
        raise HTTPException(status_code=500, detail="Ошибка при обновлении категории")
