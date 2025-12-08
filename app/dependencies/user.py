from typing import Annotated

import jwt
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status
from jwt.exceptions import InvalidTokenError

from .auth import token_dep
from .database import db_dep
from app import enums
from app import models
from app import schemas
from app.core import settings


SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES


def get_current_user(token: token_dep, db: db_dep):  # type: ignore

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        is_token_blacklisted = (
            db.query(models.JwtBlacklist).filter_by(token=token).first()
        )
        if is_token_blacklisted:
            raise HTTPException(
                status_code=status.HTTP_203_NON_AUTHORITATIVE_INFORMATION,
                detail="Invalid Or expired token",
            )

        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str | None = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = schemas.TokenData(username=username)

    except InvalidTokenError:
        raise credentials_exception

    user = (
        db.query(models.Employee)
        .filter(models.Employee.email == token_data.username)
        .first()
    )
    if user is None:
        raise credentials_exception

    payload_roles = payload.get("roles", None)

    return schemas.EmployeeOut(
        **user.__dict__,
        roles=payload_roles,
        status_code=status.HTTP_200_OK,
        detail="User fetched successfully"
    )


async def get_current_active_user(
    current_user: Annotated[schemas.EmployeeOut, Depends(get_current_user)],
):
    if current_user.account_status == enums.AccountStatus.Inactive:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user"
        )
    return current_user


current_user_dep = Annotated[schemas.EmployeeOut, Depends(get_current_active_user)]
