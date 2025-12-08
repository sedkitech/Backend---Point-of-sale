from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .globalCrud import get_object_by_id
from app.models import PriceList
from app.schemas import PriceListIn


def update_price_list(price_list_id: int, price_list_data: PriceListIn, db: Session):

    stored_price_list = get_object_by_id(price_list_id, PriceList, db)

    if not stored_price_list:
        raise SQLAlchemyError("price_lists_pkey")

    fields_to_update = price_list_data.model_dump(exclude_unset=True)
    for key, value in fields_to_update.items():
        setattr(stored_price_list, key, value)

    db.add(stored_price_list)
    db.flush()
    db.commit()
    db.refresh(stored_price_list)

    return stored_price_list


def retreive_price_list(price_list_id: int, db: Session):

    stored_price_list = get_object_by_id(price_list_id, PriceList, db)

    if not stored_price_list:
        raise SQLAlchemyError("price_lists_pkey")

    return stored_price_list
