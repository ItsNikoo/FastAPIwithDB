from fastapi import FastAPI, Depends
from starlette import status

from app.schemas import ProductSchema, ProductAddSchema, CategoryAddSchema
from app.services import get_products, create_product, get_categories, create_category
from app.setup import Base, get_session, setup_db, SessionDep

app = FastAPI()


@app.post("/setup", tags=["setup"])
async def init_db():
    await setup_db()
    return {'status': 'Success'}


# Product endpoints
@app.post("/products", tags=["POST-запросы"])
async def post_products(data: ProductAddSchema, session: SessionDep):
    result = await create_product(data, session)
    return {"id": result.id,
            "name": result.name,
            "description": result.description,
            "unit": result.unit,
            "sku": result.sku,
            "category_id": result.category_id
            }


@app.get("/products", tags=["GET-запросы"], response_model=list[ProductSchema])
async def get_products_main(session: SessionDep):
    return await get_products(session)


# Category endpoints

@app.get("/categories", tags=["GET-запросы"])
async def get_categories_main(session: SessionDep):
    return await get_categories(session)


@app.post("/categories", tags=["POST-запросы"], status_code=status.HTTP_201_CREATED)
async def post_categories(data: CategoryAddSchema, session: SessionDep):
    result = await create_category(data, session)
    return {"id": result.id, "name": result.name}

# @app.get("/products/{id}", tags=["GET-запросы"], response_model=ProductSchema)
# async def get_product(id: int, session: SessionDep):
#     product = await session.get(ProductModel, id)
#     if not product:
#         raise HTTPException(status_code=404, detail="Продукт не найден")
#     return product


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
