from datetime import date
from datetime import datetime
from typing import List

from pydantic import EmailStr

from app import enums
from app import schemas


class EmployeeBase(schemas.OurBaseModel):
    first_name: str | None = None
    last_name: str | None = None
    email: EmailStr | None = None
    number: str | None = None
    gender: enums.Gender | None = None
    phone_number: str | None = None
    address: str | None = None
    birth_date: date | None = None
    contract_type: enums.ContractType | None = None
    cnss_number: str | None = None
    roles: List[enums.RoleType] = None


class EmployeeIn(EmployeeBase):
    pass
    """
    password: str | None = None
    confirm_password: str | None = None
    """


class EditEmployee(EmployeeBase):
    password: str | None = None
    current_password: str | None = None
    new_password: str | None = None
    confirm_new_password: str | None = None
    account_status: enums.AccountStatus | None = None


class EmployeeOut(EmployeeBase, schemas.OurBaseModelOut):
    id: int | None = None
    created_at: datetime | None = None
    roles: List | str | None = None
    account_status: enums.AccountStatus | None = None


class EmployeesOut(schemas.PagedResponse):
    list: List[EmployeeOut] = []
