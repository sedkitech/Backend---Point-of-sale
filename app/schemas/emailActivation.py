from datetime import datetime
from typing import List

from pydantic import EmailStr

from app import enums
from app import schemas


class EmailActivationBase(schemas.OurBaseModel):
    employee_id: int | None = None
    email: EmailStr | None = None
    token: str | None = None
    status: enums.Status | None = None
    activation_date: datetime | None = None


class EmailActivationOut(schemas.OurBaseModelOut):
    id: int | None = None


class EmailActivations(EmailActivationOut, schemas.PagedResponse):
    list: List[EmailActivationBase] = []
