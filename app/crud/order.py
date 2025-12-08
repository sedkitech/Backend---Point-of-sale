from math import ceil

from sqlalchemy import and_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .globalCrud import get_object_by_id
from app import models


def retreive_orders_by(
    db: Session,
    current_user: type,
    paginations_params: type,
    order_Ref: int,
    session_id: int,
    receipt_number: str,
    employee_name: str,
):

    page_number = paginations_params.page_number
    page_size = paginations_params.page_size

    offset = (page_number - 1) * page_size

    filters = []

    if order_Ref is not None:
        filters.append(models.Order.id == order_Ref)
    if receipt_number is not None:
        filters.append(models.Order.number == receipt_number)

    if "Superuser" in current_user.roles or "Admin" in current_user.roles:
        if employee_name is not None:
            employee_name = employee_name.strip().lower()
            filters.append(models.Employee.first_name.ilike(f"%{employee_name}%"))
            # filters.append(models.Employee.last_name.ilike(f"%{employee_name}%"))
        if session_id is not None:
            stored_session = (
                db.query(models.Session).filter(models.Session.id == session_id).first()
            )
            if not stored_session:
                raise SQLAlchemyError("sessions_pkey")
            filters.append(models.Session.id == session_id)
    else:  # Vendor role
        raise SQLAlchemyError("session_employee_restricted")

    query = (
        db.query(models.Order)
        .join(models.Session)
        .join(models.Employee)
        .filter(and_(*filters))
    )

    stored_orders = query.offset(offset).limit(page_size).all()
    total_records = query.count()
    total_pages = ceil(total_records / page_size)

    return {
        "page_number": page_number,
        "page_size": page_size,
        "total_pages": total_pages,
        "total_records": total_records,
        "stored_list": stored_orders,
    }


def retreive_order(order_id: int, db: Session):

    stored_order = get_object_by_id(order_id, models.Order, db)

    if not stored_order:
        raise SQLAlchemyError("orders_pkey")

    return stored_order
