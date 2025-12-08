from typing import List

from app import schemas


class ProductBase(schemas.OurBaseModel):
    name: str | None = None
    description: str | None = None
    unit_price: float | None = None
    quantity: int | None = None
    image_link: str | None = None
    category_id: int | None = None


class ProductIn(ProductBase):
    pass


class ProductOut(ProductBase, schemas.OurBaseModelOut):
    id: int | None = None


class ProductsOut(schemas.PagedResponse):
    list: List[ProductOut] = []
