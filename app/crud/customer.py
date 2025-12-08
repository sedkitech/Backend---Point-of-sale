from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .globalCrud import get_object_by_id
from app.models import Customer
from app.models import PriceList
from app.schemas import CustomerIn


def retreive_customer(customer_id: int, db: Session):

    stored_customer = get_object_by_id(customer_id, Customer, db)

    if not stored_customer:
        raise SQLAlchemyError("customers_pkey")

    return stored_customer


def update_customer(customer_id: int, customer_data: CustomerIn, db: Session):

    stored_customer = get_object_by_id(customer_id, Customer, db)

    if not stored_customer:
        raise SQLAlchemyError("customers_pkey")

    if customer_data.price_list_id is not None:

        stored_price_list_id = (
            db.query(PriceList)
            .filter(PriceList.id == customer_data.price_list_id)
            .first()
        )

        if not stored_price_list_id:
            raise SQLAlchemyError("customers_price_list_id_fkey")

    fields_to_update = customer_data.model_dump(exclude_unset=True)
    for key, value in fields_to_update.items():
        setattr(stored_customer, key, value)

    db.add(stored_customer)
    db.flush()
    db.commit()
    db.refresh(stored_customer)

    return stored_customer


def remove_customer(customer_id: int, db: Session):

    stored_customer = get_object_by_id(customer_id, Customer, db)

    if not stored_customer:
        raise SQLAlchemyError("customers_pkey")

    db.delete(stored_customer)
    db.flush()
    db.commit()
