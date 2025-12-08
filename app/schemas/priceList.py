from typing import List

from app import schemas


class PriceListBase(schemas.OurBaseModel):
    name: str | None = None
    description: str | None = None


class PriceListIn(PriceListBase):
    pass


class PriceListOut(PriceListBase, schemas.OurBaseModelOut):
    id: int | None = None


class PriceListsOut(schemas.PagedResponse):
    list: List[PriceListOut] = []
