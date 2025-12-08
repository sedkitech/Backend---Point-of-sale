from typing import List

from app import schemas


class CategoryBase(schemas.OurBaseModel):
    name: str | None = None
    description: str | None = None
    icon_name: str | None = None


class CategoryIn(CategoryBase):
    pass


class CategoryOut(CategoryBase, schemas.OurBaseModelOut):
    id: int | None = None


class CategoriesOut(schemas.PagedResponse):
    list: List[CategoryOut] = []
