import uuid
from datetime import timedelta

from fastapi import HTTPException
from fastapi import status
from fastapi.encoders import jsonable_encoder
from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session

from app import enums
from app import models
from app import schemas
from app import utils
from app.core import settings
from app.services import send_email


ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES
error_keys = {"Incorrect username or password": "Incorrect username or password"}


def create_login(form_data: type, db: Session):
    try:
        user = utils.authenticate_user(form_data.username, form_data.password, db)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        stored_employee_role = (
            db.query(models.EmployeeRole)
            .filter(models.EmployeeRole.employee_id == user.id)
            .first()
        )
        roles = jsonable_encoder(stored_employee_role.role)

        access_token = utils.create_access_token(
            data={"sub": user.email, "id": user.id, "roles": roles},
            expires_delta=access_token_expires,
        )
        refresh_token = utils.create_refresh_token(
            data={"sub": user.email, "id": user.id}
        )

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }
    except InvalidTokenError:
        raise HTTPException(status_code=401, detail="Incorrect username or password")


def invalidate_token(token: str, db: Session):
    token_instance = models.JwtBlacklist(token=token)
    db.add(token_instance)
    db.flush()
    db.commit()
    db.refresh(token_instance)


def renew_access_token(token: str, db: Session):

    payload = utils.verify_token(token)
    blacklisted = db.query(models.JwtBlacklist).filter_by(token=token).first()
    if blacklisted:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Or expired token",
        )
    username: str = payload.get("sub")
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
        )

    payload_dict = dict(payload)
    new_access_token = utils.create_access_token(payload_dict)
    new_refresh_token = utils.create_refresh_token(payload_dict)

    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer",
    }


def verify_account(entry: schemas.AccountActivation, db: Session):

    token, new_password, confirm_new_password = (
        entry.token,
        entry.new_password,
        entry.confirm_new_password,
    )

    if new_password != confirm_new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Password must match!"
        )

    stored_account_activation = (
        db.query(models.AccountActivation).filter_by(token=token).first()
    )

    if not stored_account_activation:
        raise HTTPException(
            status_code=status.HTTP_203_NON_AUTHORITATIVE_INFORMATION,
            detail="Invalid token",
        )
    if stored_account_activation.status == enums.TokenStatus.Used:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Your account is already activated!",
        )

    hashed_password = utils.get_password_hash(new_password)
    db.query(models.Employee).filter(
        models.Employee.id == stored_account_activation.employee_id
    ).update(
        {"password": hashed_password, "account_status": enums.AccountStatus.Active}
    )
    db.query(models.AccountActivation).filter(
        models.AccountActivation.id == stored_account_activation.id
    ).update({"status": enums.TokenStatus.Used})

    db.flush()
    db.commit()


async def reset_pwd(email: str, db: Session):
    user = db.query(models.Employee).filter(models.Employee.email == email).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_203_NON_AUTHORITATIVE_INFORMATION,
            detail="Couldn't find your Account",
        )

    if user.account_status == enums.AccountStatus.Inactive:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Your account is not activated! Please activate your account before resetting your password.",
        )
    reset_password_instance = models.ResetPassword(
        employee_id=user.id,
        email=user.email,
        token=uuid.uuid4(),
        status=enums.TokenStatus.Pending,
    )
    db.add(reset_password_instance)
    db.flush()

    email_to_send = {
        "email": [email],
        "body": {
            "first_name": user.first_name,
            "last_name": user.last_name,
            "reset_url": f"{settings.FRONTEND_URL}/auth/reset_password/new_password?token={reset_password_instance.token}",
        },
        "subject": "POS - Reset Password",
        "template_name": "reset_password.html",
    }
    await send_email(email_to_send)

    db.commit()
    db.refresh(reset_password_instance)


def make_new_password(
    entry: schemas.ResetPassword,
    db: Session,
):
    token = entry.token
    new_password = entry.new_password
    confirm_new_password = entry.confirm_new_password

    if new_password != confirm_new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Password must match!"
        )

    stored_reset_password = (
        db.query(models.ResetPassword).filter_by(token=token).first()
    )

    if not stored_reset_password:
        raise HTTPException(
            status_code=status.HTTP_203_NON_AUTHORITATIVE_INFORMATION,
            detail="Invalid token",
        )
    if stored_reset_password.status == enums.TokenStatus.Used:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already Reseted your Account!",
        )

    hashed_password = utils.get_password_hash(new_password)
    db.query(models.Employee).filter(
        models.Employee.id == stored_reset_password.employee_id
    ).update({"password": hashed_password})
    db.query(models.ResetPassword).filter(
        models.ResetPassword.id == stored_reset_password.id
    ).update({"status": enums.TokenStatus.Used})

    db.flush()
    db.commit()
