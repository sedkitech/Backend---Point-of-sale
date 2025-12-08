from typing import List

from app import schemas


class OrderLineBase(schemas.OurBaseModel):
    order_id: int | None = None
    product_id: int | None = None
    unit_price: float | None = None
    quantity: int | None = None
    total_price: float | None = None


class OrderLineIn(OrderLineBase):
    pass


class OrderLineOut(OrderLineBase, schemas.OurBaseModelOut):
    id: int | None = None


class OrderLinesOut(schemas.PagedResponse):
    list: List[OrderLineOut] = []
