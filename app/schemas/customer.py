from typing import List

from pydantic import EmailStr

from app import schemas


class CustomerBase(schemas.OurBaseModel):
    name: str | None = None
    email: EmailStr | None = None
    price_list_id: int | None = None


class CustomerIn(CustomerBase):
    pass


class CustomerOut(CustomerBase, schemas.OurBaseModelOut):
    id: int | None = None


class CustomersOut(schemas.PagedResponse):
    list: List[CustomerOut] = []
