from fastapi import APIRouter
from fastapi import Depends
from fastapi import status

from app import models
from app import schemas
from app.crud import create_object
from app.crud import get_all_objects
from app.crud import remove_price_list_line
from app.crud import retreive_price_list_line
from app.crud import update_price_list_line
from app.dependencies import db_dep
from app.dependencies import pagination_dep
from app.dependencies import role_checker
from app.models import PriceListLine
from app.utils import add_error
from app.utils import get_error_message

router = APIRouter()

roles_allowed = Depends(role_checker(["Superuser", "Admin"]))


error_keys = {
    "price_list_lines_pkey": "Invalid price list line id",
    "price_list_lines_price_list_id_fkey": "Invalid price list id",
    "price_list_lines_product_id_fkey": "Invalid product id",
    "ck_price_list_lines_start_date_lte_end_date": "Invalid date",
}


@router.post("/", response_model=schemas.PriceListLineOut, dependencies=[roles_allowed])
def add_price_list_line(
    price_list_line_data: schemas.PriceListLineIn,
    db: db_dep,
):
    try:

        price_list_line_instance = create_object(
            price_list_line_data, PriceListLine, db
        )

        return schemas.PriceListLineOut(
            detail="Price list line created successfully",
            status_code=status.HTTP_201_CREATED,
            **price_list_line_instance.__dict__,
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.patch(
    "/{price_list_line_id}",
    response_model=schemas.PriceListLineOut,
    dependencies=[roles_allowed],
)
def edit_price_list_line(
    price_list_line_id: int,
    price_list_line_data: schemas.PriceListLineIn,
    db: db_dep,
):
    try:

        stored_price_list_line = update_price_list_line(
            price_list_line_id, price_list_line_data, db
        )

        return schemas.PriceListLineOut(
            detail="Price list line updated successfully",
            status_code=status.HTTP_200_OK,
            **stored_price_list_line.__dict__,
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.get("/", response_model=schemas.PriceListLinesOut, dependencies=[roles_allowed])
def get_all_price_list_line(db: db_dep, paginations_params: pagination_dep):
    try:

        data = get_all_objects(models.PriceListLine, db, paginations_params)

        return schemas.PriceListLinesOut(
            detail="Price list line retrieved successfully",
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
    "/{price_list_line_id}",
    response_model=schemas.PriceListLineOut,
    dependencies=[roles_allowed],
)
def get_price_list_line_by_id(price_list_line_id: int, db: db_dep):
    try:

        stored_price_list_line = retreive_price_list_line(price_list_line_id, db)

        return schemas.PriceListLineOut(
            detail="Price list line retrieved successfully",
            status_code=status.HTTP_200_OK,
            **stored_price_list_line.__dict__,
        )
    except Exception as e:
        add_error(e, db)
        return schemas.OurBaseModelOut(
            detail=get_error_message(e, error_keys),
            status_code=status.HTTP_400_BAD_REQUEST,
        )


@router.delete(
    "/{price_list_line_id}",
    response_model=schemas.OurBaseModelOut,
    dependencies=[roles_allowed],
)
def delete_price_list_line(price_list_line_id: int, db: db_dep):
    try:

        remove_price_list_line(price_list_line_id, db)

        return schemas.OurBaseModelOut(
            detail="Price list line deleted successfully",
            status_code=status.HTTP_204_NO_CONTENT,
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            detail=get_error_message(e, error_keys),
            status_code=status.HTTP_400_BAD_REQUEST,
        )
