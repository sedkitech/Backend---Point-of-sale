from typing import Dict
from typing import List

from pydantic import BaseModel
from pydantic import EmailStr

from app import enums


class OurBaseModel(BaseModel):
    class Config:
        from_attributes = True


class OurBaseModelOut(OurBaseModel):
    detail: str | None = None
    status_code: int | None = None


class PagedResponse(OurBaseModelOut):
    page_number: int | None = None
    page_size: int | None = None
    total_pages: int | None = None
    total_records: int | None = None


class TokenResponse(OurBaseModelOut):
    access_token: str
    refresh_token: str
    token_type: str


class TokenData(OurBaseModelOut):
    username: str | None = None


class ResetEmail(OurBaseModelOut):
    email: str | None = None


class ResetPassword(OurBaseModelOut):
    token: str | None = None
    new_password: str | None = None
    confirm_new_password: str | None = None


class AccountActivation(OurBaseModelOut):
    token: str | None = None
    new_password: str | None = None
    confirm_new_password: str | None = None


class ErrorOut(OurBaseModelOut):
    orig: str | None = None
    params: str | None = None
    statement: str | None = None


class EmailBase(OurBaseModel):
    email: List[EmailStr] | None = None
    body: dict | None = None
    subject: str | None = None
    template_name: str | None = None


class EmailOut(EmailBase, OurBaseModelOut):
    pass


class EmailsOut(PagedResponse):
    list: List[EmailOut] = []
