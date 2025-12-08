from datetime import datetime
from typing import List

from app import schemas


class OrderBase(schemas.OurBaseModel):
    number: str | None = None
    total_price: float | None = None
    created_at: datetime | None = None

    price_list_id: int | None = None
    customer_id: int | None = None
    session_id: int | None = None


class OrderIn(OrderBase):
    pass


class OrderOut(OrderBase, schemas.OurBaseModelOut):
    id: int | None = None


class OrdersOut(schemas.PagedResponse):
    list: List[OrderOut] = []
