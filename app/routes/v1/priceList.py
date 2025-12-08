from fastapi import APIRouter
from fastapi import Depends
from fastapi import status

from app import models
from app import schemas
from app.crud import create_object
from app.crud import get_all_objects
from app.crud import retreive_price_list
from app.crud import update_price_list
from app.dependencies import db_dep
from app.dependencies import pagination_dep
from app.dependencies import role_checker
from app.utils import add_error
from app.utils import get_error_message

router = APIRouter()

roles_allowed = Depends(role_checker(["Superuser", "Admin"]))

error_keys = {
    "price_lists_pkey": "Invalid price list id",
}


@router.post("/", response_model=schemas.PriceListOut, dependencies=[roles_allowed])
def add_price_list(
    price_list_data: schemas.PriceListIn,
    db: db_dep,
):
    try:
        price_list_instance = create_object(price_list_data, models.PriceList, db)

        return schemas.PriceListOut(
            **price_list_instance.__dict__,
            detail="Price list created successfully",
            status_code=status.HTTP_201_CREATED,
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.put(
    "/{price_list_id}",
    response_model=schemas.PriceListOut,
    dependencies=[roles_allowed],
)
def edit_price_list(
    price_list_id: int,
    price_list_data: schemas.PriceListIn,
    db: db_dep,
):
    try:

        stored_price_list = update_price_list(price_list_id, price_list_data, db)

        return schemas.PriceListOut(
            **stored_price_list.__dict__,
            detail="Price list updated successfully",
            status_code=status.HTTP_201_CREATED,
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.get("/", response_model=schemas.PriceListsOut, dependencies=[roles_allowed])
def get_all_price_list(db: db_dep, paginations_params: pagination_dep):
    try:

        data = get_all_objects(models.PriceList, db, paginations_params)

        return schemas.PriceListsOut(
            detail="price lists retrieved successfully",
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
    "/{price_list_id}",
    response_model=schemas.PriceListOut,
    dependencies=[roles_allowed],
)
def get_price_list_by_id(price_list_id: int, db: db_dep):
    try:

        stored_price_list = retreive_price_list(price_list_id, db)

        return schemas.PriceListOut(
            detail="Price list retrieved successfully",
            status_code=status.HTTP_200_OK,
            **stored_price_list.__dict__,
        )
    except Exception as e:
        add_error(e, db)
        return schemas.OurBaseModelOut(
            detail=get_error_message(e, error_keys),
            status_code=status.HTTP_400_BAD_REQUEST,
        )
