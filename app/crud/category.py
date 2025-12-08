from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .globalCrud import get_object_by_id
from app.models import Category
from app.models import Product
from app.schemas import CategoryIn


def retreive_category(category_id: int, db: Session):

    stored_category = get_object_by_id(category_id, Category, db)

    if not stored_category:
        raise SQLAlchemyError("categories_pkey")

    return stored_category


def update_category(category_id: int, category_data: CategoryIn, db: Session):

    stored_category = get_object_by_id(category_id, Category, db)

    if not stored_category:
        raise SQLAlchemyError("categories_pkey")

    category_data_dict = category_data.model_dump(exclude_unset=True)
    for key, value in category_data_dict.items():
        setattr(stored_category, key, value)

    db.add(stored_category)
    db.flush()
    db.commit()
    db.refresh(stored_category)

    return stored_category


def remove_category(category_id: int, db: Session):

    stored_category = get_object_by_id(category_id, Category, db)
    if not stored_category:
        raise SQLAlchemyError("categories_pkey")

    stored_products = db.query(Product).filter(Product.category_id == category_id).all()

    if len(stored_products) > 0:
        raise Exception("category_has_products")

    db.delete(stored_category)
    db.flush()
    db.commit()
