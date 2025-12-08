from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .globalCrud import get_object_by_id
from app.models import PriceList
from app.models import PriceListLine
from app.models import Product
from app.schemas import PriceListLineIn


def update_price_list_line(
    price_list_line_id: int, price_list_line_data: PriceListLineIn, db: Session
):

    stored_price_list_line = (
        db.query(PriceListLine).filter(PriceListLine.id == price_list_line_id).first()
    )
    if not stored_price_list_line:
        raise SQLAlchemyError("price_list_lines_pkey")

    if price_list_line_data.product_id is not None:

        stored_product_id = (
            db.query(Product)
            .filter(Product.id == price_list_line_data.product_id)
            .first()
        )
        if not stored_product_id:
            raise SQLAlchemyError("price_list_lines_product_id_fkey")

    if price_list_line_data.price_list_id is not None:

        stored_price_list_id = (
            db.query(PriceList)
            .filter(PriceList.id == price_list_line_data.price_list_id)
            .first()
        )
        if not stored_price_list_id:
            raise SQLAlchemyError("price_list_lines_price_list_id_fkey")

    fields_to_update = price_list_line_data.model_dump(exclude_unset=True)
    for key, value in fields_to_update.items():
        setattr(stored_price_list_line, key, value)

    db.add(stored_price_list_line)
    db.flush()

    db.commit()
    db.refresh(stored_price_list_line)

    return stored_price_list_line


def retreive_price_list_line(price_list_line_id: int, db: Session):

    stored_price_list_line = get_object_by_id(price_list_line_id, PriceListLine, db)

    if not stored_price_list_line:
        raise SQLAlchemyError("price_list_lines_pkey")

    return stored_price_list_line


def remove_price_list_line(price_list_line_id: int, db: Session):

    stored_price_list_line = get_object_by_id(price_list_line_id, PriceListLine, db)

    stored_price_list_line = (
        db.query(PriceListLine).filter(PriceListLine.id == price_list_line_id).first()
    )
    if not stored_price_list_line:
        raise SQLAlchemyError("price_list_lines_pkey")

    db.delete(stored_price_list_line)
    db.flush()
    db.commit()
