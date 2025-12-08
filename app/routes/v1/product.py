from fastapi import APIRouter
from fastapi import Depends
from fastapi import status

from app import models
from app import schemas
from app.crud import create_object
from app.crud import get_all_objects
from app.crud import remove_product
from app.crud import retreive_product
from app.crud import retreive_products_by
from app.crud import update_product
from app.dependencies import db_dep
from app.dependencies import pagination_dep
from app.dependencies import role_checker
from app.utils import add_error
from app.utils import get_error_message


router = APIRouter()

roles_allowed = Depends(role_checker(["Superuser", "InventoryManager"]))

roles_allowed_for_view_stock_and_categories = Depends(
    role_checker(["Superuser", "InventoryManager", "Vendor"])
)


error_keys = {
    "products_pkey": "Invalid product id",
    "products_category_id_fkey": "Invalid category id",
    "min_price": "min_price cannot be greater than max_price",
    "min_quantity": "min_quantity cannot be greater than max_quantity",
    "order_line_pkey": "You can only delete product which are not used in any order, this product is used in an order",
}


@router.post("/", response_model=schemas.ProductOut, dependencies=[roles_allowed])
def add_product(product_data: schemas.ProductIn, db: db_dep):
    try:
        product_instance = create_object(product_data, models.Product, db)

        return schemas.ProductOut(
            detail="Product created successfully",
            status_code=status.HTTP_201_CREATED,
            **product_instance.__dict__,
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.patch(
    "/{product_id}", response_model=schemas.ProductOut, dependencies=[roles_allowed]
)
def edit_product(product_id: int, product_data: schemas.ProductIn, db: db_dep):
    try:

        stored_product = update_product(product_id, product_data, db)

        return schemas.ProductOut(
            detail="Product updated successfully",
            status_code=status.HTTP_200_OK,
            **stored_product.__dict__,
        )
    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.get(
    "/search_by",
    response_model=schemas.ProductsOut,
    dependencies=[roles_allowed_for_view_stock_and_categories],
)
def get_products_searched_by(
    db: db_dep,
    paginations_params: pagination_dep,
    product_name: str | None = None,
    category_name: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    min_quantity: int | None = None,
    max_quantity: int | None = None,
):

    try:

        data = retreive_products_by(
            db,
            paginations_params,
            product_name,
            category_name,
            min_price,
            max_price,
            min_quantity,
            max_quantity,
        )

        return schemas.ProductsOut(
            detail="Products retrieved successfully",
            status_code=status.HTTP_200_OK,
            page_number=data.get("page_number"),
            page_size=data.get("page_size"),
            total_pages=data.get("total_pages"),
            total_records=data.get("total_records"),
            list=data.get("stored_list"),
        )
    except Exception as e:
        add_error(e, db)
        return schemas.OurBaseModelOut(
            detail=get_error_message(e, error_keys),
            status_code=status.HTTP_200_OK,
        )


@router.get(
    "/",
    response_model=schemas.ProductsOut,
    dependencies=[roles_allowed_for_view_stock_and_categories],
)
def get_all_products(db: db_dep, paginations_params: pagination_dep):
    try:
        data = get_all_objects(models.Product, db, paginations_params)

        return schemas.ProductsOut(
            detail="Products retrieved successfully",
            status_code=status.HTTP_200_OK,
            page_number=data.get("page_number"),
            page_size=data.get("page_size"),
            total_pages=data.get("total_pages"),
            total_records=data.get("total_records"),
            list=data.get("stored_list"),
        )
    except Exception as e:
        add_error(e, db)
        return schemas.OurBaseModelOut(
            detail=get_error_message(e, error_keys),
            status_code=status.HTTP_400_BAD_REQUEST,
        )


@router.get(
    "/{product_id}",
    response_model=schemas.ProductOut,
    dependencies=[roles_allowed_for_view_stock_and_categories],
)
def get_product_by_id(product_id: int, db: db_dep):
    try:
        stored_product = retreive_product(product_id, db)

        return schemas.ProductOut(
            detail="Product retrieved successfully",
            status_code=status.HTTP_200_OK,
            **stored_product.__dict__,
        )
    except Exception as e:
        add_error(e, db)
        return schemas.OurBaseModelOut(
            detail=get_error_message(e, error_keys),
            status_code=status.HTTP_400_BAD_REQUEST,
        )


# We can only delete product which are not used in any order line
@router.delete(
    "/{product_id}",
    response_model=schemas.OurBaseModelOut,
    dependencies=[roles_allowed],
)
def delete_product(
    product_id: int,
    db: db_dep,
):
    try:

        remove_product(product_id, db)

        return schemas.OurBaseModelOut(
            detail="Product deleted successfully",
            status_code=status.HTTP_204_NO_CONTENT,
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            detail=get_error_message(e, error_keys),
            status_code=status.HTTP_400_BAD_REQUEST,
        )
