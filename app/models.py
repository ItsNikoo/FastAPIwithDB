from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.setup import Base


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