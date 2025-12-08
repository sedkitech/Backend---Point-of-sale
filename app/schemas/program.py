from datetime import date
from typing import List

from app import enums
from app import schemas


class ProgramBase(schemas.OurBaseModel):
    name: str | None = None
    description: str | None = None
    program_type: enums.ProgramType | None = None
    start_date: date | None = None
    end_date: date | None = None
    discount: float | None = None
    product_buy_id: int | None = None
    product_get_id: int | None = None
    item_count: int | None = None


class ProgramIn(ProgramBase):
    pass


class ProgramOut(ProgramBase, schemas.OurBaseModelOut):
    id: int | None = None


class ProgramsOut(schemas.PagedResponse):
    list: List[ProgramOut] = []
