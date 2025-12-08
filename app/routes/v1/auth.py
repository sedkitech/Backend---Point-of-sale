from typing import Annotated

import jwt
from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status
from fastapi.security import OAuth2PasswordRequestForm
from jwt.exceptions import InvalidTokenError
from sqlalchemy.exc import SQLAlchemyError

from app import enums
from app import schemas
from app import utils
from app.core import settings
from app.crud import create_login
from app.crud import invalidate_token
from app.crud import make_new_password
from app.crud import renew_access_token
from app.crud import reset_pwd
from app.crud import verify_account
from app.dependencies import db_dep
from app.dependencies import get_current_user
from app.dependencies import token_dep

router = APIRouter()

ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES


error_keys = {
    "employees_pkey": "Invalid employee id",
    "account_activations_email_key": "Email already activated",
    "account_activations_employee_id_fkey": "Invalid employee id",
    "account_activations_pkey": "Invalid account_activations id",
    "jwt_blacklists_pkey": "Invalid jwt_blacklists id",
    "Incorrect username or password": "Incorrect username or password",
}


@router.post("/token", response_model=schemas.TokenResponse)
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: db_dep,
) -> schemas.TokenResponse:
    try:
        data = create_login(form_data, db)

    except jwt.exceptions.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Incorrect username or password")

    return schemas.TokenResponse(
        detail="Welcome, you're logged in",
        status_code=status.HTTP_201_CREATED,
        access_token=data.get("access_token"),
        refresh_token=data.get("refresh_token"),
        token_type=data.get("token_type"),
    )


async def get_active_user(
    current_user: Annotated[schemas.EmployeeOut, Depends(get_current_user)],
):
    if current_user.account_status == enums.AccountStatus.Inactive:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Inactive user"
        )

    return True


@router.get("/logout", response_model=schemas.OurBaseModelOut)
def revoke_token(
    token: token_dep,
    db: db_dep,
):

    try:
        invalidate_token(token, db)

        return schemas.OurBaseModelOut(
            status_code=status.HTTP_200_OK, detail="Logged Out Successfully"
        )

    except SQLAlchemyError as e:
        db.rollback()
        utils.add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=utils.get_error_message(e, error_keys),
        )


@router.get("/refresh_token", response_model=schemas.TokenResponse)
async def refresh_access_token(
    token: token_dep,
    db: db_dep,
):
    try:
        data = renew_access_token(token, db)

        return schemas.TokenResponse(
            detail="Token refreshed successfully",
            status_code=status.HTTP_201_CREATED,
            access_token=data.get("access_token"),
            refresh_token=data.get("refresh_token"),
            token_type=data.get("token_type"),
        )

    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
        )


@router.post("/account_activation")
def activate_account(
    entry: schemas.AccountActivation,
    db: db_dep,
):
    try:
        verify_account(entry, db)

        return schemas.OurBaseModelOut(
            status_code=status.HTTP_201_CREATED,
            detail="Account activated successfully",
        )

    except SQLAlchemyError as e:
        db.rollback()
        utils.add_error(e, db)

        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=utils.get_error_message(e, error_keys),
        )


@router.post("/reset_password")
async def reset_password(
    entry: schemas.ResetEmail,
    db: db_dep,
):
    try:

        await reset_pwd(entry.email, db)

        return schemas.OurBaseModelOut(
            status_code=status.HTTP_201_CREATED,
            detail="Email Sent Successfully, go check you're Email",
        )

    except SQLAlchemyError as e:
        utils.add_error(e, db)

        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Couldn't sent you a Reset Email",
        )


@router.post("/reset_password/new_password")
def create_new_password(
    entry: schemas.ResetPassword,
    db: db_dep,
):
    try:

        make_new_password(entry, db)

        return schemas.OurBaseModelOut(
            status_code=status.HTTP_201_CREATED, detail="Password Reseted successfully"
        )

    except SQLAlchemyError as e:
        db.rollback()
        utils.add_error(e, db)

        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Couldn't resetting your password",
        )
