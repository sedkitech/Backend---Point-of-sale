from datetime import datetime
from typing import List

from app import enums
from app import schemas


class SessionBase(schemas.OurBaseModel):
    employee_id: int | None = None
    opened_at: datetime | None = None
    closed_at: datetime | None = None
    status: enums.SessionStatus | None = None


class SessionIn(SessionBase):
    pass


class SessionOut(SessionBase, schemas.OurBaseModelOut):
    id: int | None = None


class SessionsOut(schemas.PagedResponse):
    list: List[SessionOut] = []
