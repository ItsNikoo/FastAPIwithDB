from fastapi import FastAPI, Depends, HTTPException

from sqlalchemy.orm import Mapped, relationship
from sqlalchemy.testing.schema import mapped_column
from sqlalchemy import select, ForeignKey

from typing import Annotated

from pydantic import BaseModel, Field, field_validator

from database import engine, SessionDep, Base

app = FastAPI()


class ProductModel(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    description: Mapped[str]
    unit: Mapped[str]
    sku: Mapped[str]
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))

    category: Mapped["CategoryModel"] = relationship(
        "CategoryModel",
        back_populates="products"
    )


class CategoryModel(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]

    products: Mapped["ProductModel"] = relationship(
        "ProductModel",
        back_populates="category"
    )


@app.post("/setup", tags=["Инициализация БД"])
async def setup_db():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)
    return {'status': 'Success'}


class ProductAddSchema(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1, max_length=1000)
    unit: str = Field(min_length=1, max_length=50)
    sku: str = Field(min_length=1, max_length=100)
    category_id: int


class ProductSchema(ProductAddSchema):
    id: int


class ProductUpdateSchema(BaseModel):
    name: str
    description: str
    unit: str
    sku: str
    category_id: int


@app.post("/products", tags=["POST-запросы"])
async def create_product(data: ProductAddSchema, session: SessionDep):
    new_product = ProductModel(
        name=data.name,
        description=data.description,
        unit=data.unit,
        sku=data.sku,
        category_id=data.category_id
    )
    session.add(new_product)
    await session.commit()
    return {"status": "success"}


@app.get("/products", tags=["GET-запросы"], response_model=list[ProductSchema])
async def get_products(session: SessionDep):
    query = select(ProductModel)
    result = await session.execute(query)
    products = result.scalars().all()
    return products


@app.get("/products/{id}", tags=["GET-запросы"], response_model=ProductSchema)
async def get_product(id: int, session: SessionDep):
    product = await session.get(ProductModel, id)
    if not product:
        raise HTTPException(status_code=404, detail="Продукт не найден")
    return product


# @app.patch("/products/{id}", tags=["PATCH-запросы"], response_model=ProductSchema)
# async def update_product(id: int, data: ProductUpdateSchema, session: SessionDep):
#     product = await session.get(ProductModel, id)
#     if not product:
#         raise HTTPException(status_code=404, detail="Продукт не найден")
#     if data.title is not None:
#         product.title = data.title
#     if data.quantity is not None:
#         product.quantity = data.quantity
#
#     await session.commit()
#     await session.refresh(product)
#     return product
#
#
# @app.delete("/products/{id}", tags=["DELETE-запросы"])
# async def delete_product(id: int, session: SessionDep):
#     product = await session.get(ProductModel, id)
#     if not product:
#         raise HTTPException(status_code=404, detail="Продукт не найден")
#     await session.delete(product)
#     await session.commit()
#     return {"status": "success"}
