from math import ceil

from sqlalchemy import and_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .globalCrud import get_object_by_id
from app.models import Category
from app.models import OrderLine
from app.models import Product
from app.schemas import ProductIn


def update_product(product_id: int, product_data: ProductIn, db: Session):

    stored_product = get_object_by_id(product_id, Product, db)

    if not stored_product:
        raise SQLAlchemyError("products_pkey")

    fields_to_update = product_data.model_dump(exclude_unset=True)
    for key, value in fields_to_update.items():
        setattr(stored_product, key, value)

    db.add(stored_product)
    db.flush()

    db.commit()
    db.refresh(stored_product)

    return stored_product


def retreive_product(product_id: int, db: Session):

    stored_product = get_object_by_id(product_id, Product, db)

    if not stored_product:
        raise SQLAlchemyError("products_pkey")

    return stored_product


def retreive_products_by(
    db: Session,
    paginations_params: type,
    product_name: str,
    category_name: str,
    min_price: float,
    max_price: float,
    min_quantity: int,
    max_quantity: int,
):

    page_number = paginations_params.page_number
    page_size = paginations_params.page_size

    offset = (page_number - 1) * page_size

    if min_price is not None and max_price is not None and min_price > max_price:
        raise ValueError("min_price")
    if (
        min_quantity is not None
        and max_quantity is not None
        and min_quantity > max_quantity
    ):
        raise ValueError("min_quantity")

    filters = []

    if category_name:
        category_name = category_name.strip().lower()
        filters.append(Category.name.ilike(f"%{category_name}%"))
    if product_name:
        product_name = product_name.strip().lower()
        filters.append(Product.name.ilike(f"%{product_name}%"))
    if min_price is not None:
        filters.append(Product.unit_price >= min_price)
    if max_price is not None:
        filters.append(Product.unit_price <= max_price)
    if min_quantity is not None:
        filters.append(Product.quantity >= min_quantity)
    if max_quantity is not None:
        filters.append(Product.quantity <= max_quantity)

    query = db.query(Product).join(Category).filter(and_(*filters))

    stored_products = query.offset(offset).limit(page_size).all()
    total_records = query.count()
    total_pages = ceil(total_records / page_size)

    return {
        "page_number": page_number,
        "page_size": page_size,
        "total_pages": total_pages,
        "total_records": total_records,
        "stored_list": stored_products,
    }


def remove_product(product_id: int, db: Session):

    stored_product = get_object_by_id(product_id, Product, db)

    if not stored_product:
        raise SQLAlchemyError("products_pkey")

    stored_order_line = (
        db.query(OrderLine).filter(OrderLine.product_id == product_id).first()
    )
    if stored_order_line:
        raise SQLAlchemyError("order_line_pkey")

    db.delete(stored_product)
    db.flush()
    db.commit()
