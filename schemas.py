from pydantic import BaseModel, Field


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


class CategoryAddSchema(BaseModel):
    name: str = Field(min_length=1, max_length=255)


class CategorySchema(CategoryAddSchema):
    id: int