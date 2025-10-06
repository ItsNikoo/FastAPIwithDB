from fastapi import FastAPI, Depends, HTTPException

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped
from sqlalchemy.testing.schema import mapped_column
from sqlalchemy import select

from typing import Annotated

from pydantic import BaseModel, Field

app = FastAPI()

engine = create_async_engine('sqlite+aiosqlite:///warehouse.db')

new_session = async_sessionmaker(engine, expire_on_commit=False)


async def get_session():
    async with new_session() as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(get_session)]


class Base(DeclarativeBase):
    pass


class ProductModel(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    quantity: Mapped[int]


@app.post("/setup", tags=["Инициализация БД"])
async def setup_db():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)
    return {'status': 'Success'}


class ProductAddSchema(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    quantity: int = Field(ge=0)


class ProductSchema(ProductAddSchema):
    id: int

class ProductUpdateSchema(BaseModel):
    title: str  | None = None
    quantity: int | None = None


@app.post("/products", tags=["POST-запросы"])
async def create_product(data: ProductAddSchema, session: SessionDep):
    new_product = ProductModel(
        title=data.title,
        quantity=data.quantity,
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


@app.patch("/products/{id}", tags=["PATCH-запросы"], response_model=ProductSchema)
async def update_product(id: int, data: ProductUpdateSchema, session: SessionDep):
    product = await session.get(ProductModel, id)
    if not product:
        raise HTTPException(status_code=404, detail="Продукт не найден")
    if data.title is not None:
        product.title = data.title
    if data.quantity is not None:
        product.quantity = data.quantity

    await session.commit()
    await session.refresh(product)
    return product

@app.delete("/products/{id}", tags=["DELETE-запросы"])
async def delete_product(id: int, session: SessionDep):
    product = await session.get(ProductModel, id)
    if not product:
        raise HTTPException(status_code=404, detail="Продукт не найден")
    await session.delete(product)
    await session.commit()
    return {"status": "success"}