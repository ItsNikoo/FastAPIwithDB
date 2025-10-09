from fastapi import FastAPI, HTTPException
from sqlalchemy import select

from database import SessionDep, setup_database
from models import ProductModel
from schemas import ProductAddSchema, ProductSchema, ProductUpdateSchema

app = FastAPI()


@app.post("/setup", tags=["Инициализация БД"])
async def setup_db():
    return await setup_database()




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


@app.patch("/products/{id}", tags=["PATCH-запросы"], response_model=ProductSchema)
async def update_product(id: int, data: ProductUpdateSchema, session: SessionDep):
    product = await session.get(ProductModel, id)
    if not product:
        raise HTTPException(status_code=404, detail="Продукт не найден")
    
    product.name = data.name
    product.description = data.description
    product.unit = data.unit
    product.sku = data.sku
    product.category_id = data.category_id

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