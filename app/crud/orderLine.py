from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .globalCrud import get_object_by_id
from app import models


def retreive_order_line(order_line_id: int, db: Session):

    stored_order_line = get_object_by_id(order_line_id, models.OrderLine, db)

    if not stored_order_line:
        raise SQLAlchemyError("order_lines_pkey")

    return stored_order_line
