from math import ceil

from sqlalchemy import and_
from sqlalchemy import func
from sqlalchemy import or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .globalCrud import get_object_by_id
from app import enums
from app import models
from app.schemas import SessionIn


async def create_session(current_user: type, db: Session):

    # Check if the employee has an active session
    active_session = (
        db.query(models.Session)
        .filter(
            models.Session.employee_id == current_user.id,
            models.Session.status == enums.SessionStatus.Opened,
        )
        .first()
    )

    if active_session:
        raise SQLAlchemyError("active_session_already_exists")

    new_session_instance = models.Session(employee_id=current_user.id)
    db.add(new_session_instance)
    db.flush()
    db.commit()
    db.refresh(new_session_instance)

    return new_session_instance


def update_session(
    session_id: int, session_data: SessionIn, db: Session, current_user: type
):

    stored_session = get_object_by_id(session_id, models.Session, db)

    if not stored_session:
        raise SQLAlchemyError("sessions_pkey")

    if "Superuser" in current_user.roles:
        pass
    else:  # Vendor role
        stored_session = (
            db.query(models.Session)
            .filter(
                and_(
                    models.Session.id == session_id,
                    models.Session.employee_id == current_user.id,
                )
            )
            .first()
        )
        if not stored_session:
            raise SQLAlchemyError("session_restricted")

        # Update session status
    if session_data.status == stored_session.status:
        raise SQLAlchemyError("invalid_status")
    elif session_data.status == enums.SessionStatus.Opened:
        raise SQLAlchemyError("invalid_status")

    elif session_data.status == enums.SessionStatus.Closed:
        stored_session.status = enums.SessionStatus.Closed
        session_data.closed_at = func.now()

    elif session_data.status == enums.SessionStatus.Paused:
        if (stored_session.status == enums.SessionStatus.Opened) | (
            stored_session.status == enums.SessionStatus.Continued
        ):
            stored_session.status = enums.SessionStatus.Paused
        else:
            raise SQLAlchemyError("invalid_status")

    elif session_data.status == enums.SessionStatus.Continued:
        if stored_session.status == enums.SessionStatus.Paused:
            stored_session.status = enums.SessionStatus.Continued
        else:
            raise SQLAlchemyError("invalid_status")
    else:
        raise SQLAlchemyError("invalid_status")

    db.add(stored_session)
    db.flush()
    db.commit()
    db.refresh(stored_session)

    return stored_session


def retreive_session_by_employee_name(
    employee_name: str, db: Session, paginations_params: type
):

    page_number = paginations_params.page_number
    page_size = paginations_params.page_size

    offset = (page_number - 1) * page_size
    name = employee_name.strip().lower()

    query = (
        db.query(models.Session)
        .join(models.Employee, models.Session.employee_id == models.Employee.id)
        .filter(
            or_(
                models.Employee.first_name.ilike(f"%{name}%"),
                models.Employee.last_name.ilike(f"%{name}%"),
            )
        )
    )
    stored_sessions = query.offset(offset).limit(page_size).all()
    total_records = query.count()
    total_pages = ceil(total_records / page_size)

    return {
        "page_number": page_number,
        "page_size": page_size,
        "total_pages": total_pages,
        "total_records": total_records,
        "stored_list": stored_sessions,
    }


def retreive_all_sessions(db: Session, current_user: type, paginations_params: type):

    page_number = paginations_params.page_number
    page_size = paginations_params.page_size

    offset = (page_number - 1) * page_size
    query = db.query(models.Session)
    if "Superuser" in current_user.roles:
        pass
    else:  # Vendor role
        query = query.filter(models.Session.employee_id == current_user.id)
    stored_sessions = query.offset(offset).limit(page_size).all()
    total_records = query.count()
    total_pages = ceil(total_records / page_size)

    return {
        "page_number": page_number,
        "page_size": page_size,
        "total_pages": total_pages,
        "total_records": total_records,
        "stored_list": stored_sessions,
    }
