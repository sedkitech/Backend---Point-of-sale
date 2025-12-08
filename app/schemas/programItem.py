from typing import List

from app import enums
from app import schemas


class ProgramItemBase(schemas.OurBaseModel):
    code: str | None = None
    status: enums.Status | None = None
    program_id: int | None = None
    order_id: int | None = None


class ProgramItemIn(ProgramItemBase):
    pass


class ProgramItemOut(ProgramItemBase, schemas.OurBaseModelOut):
    id: int | None = None


class ProgramItemsOut(schemas.PagedResponse):
    list: List[ProgramItemOut] = []
