from datetime import date
from typing import List

from app import schemas


class PriceListLineBase(schemas.OurBaseModel):
    new_price: float | None = None
    min_quantity: int | None = None
    start_date: date | None = None
    end_date: date | None = None
    price_list_id: int | None = None
    product_id: int | None = None


class PriceListLineIn(PriceListLineBase):
    pass


class PriceListLineOut(PriceListLineBase, schemas.OurBaseModelOut):
    id: int | None = None


class PriceListLinesOut(schemas.PagedResponse):
    list: List[PriceListLineOut] = []
