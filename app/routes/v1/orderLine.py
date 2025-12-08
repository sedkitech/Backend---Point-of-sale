from fastapi import APIRouter
from fastapi import Depends
from fastapi import status

from app import models
from app import schemas
from app.crud import create_object
from app.crud import get_all_objects
from app.crud import retreive_order_line
from app.dependencies import db_dep
from app.dependencies import pagination_dep
from app.dependencies import role_checker
from app.utils import add_error
from app.utils import get_error_message

router = APIRouter()

roles_allowed = Depends(role_checker(["Superuser", "Admin"]))


error_keys = {
    "order_lines_pkey": "Invalid order line id",
    "order_lines_order_id_fkey": "Invalid order id",
    "order_lines_product_id_fkey": "Invalid product id",
}


@router.post("/", response_model=schemas.OrderLineOut, dependencies=[roles_allowed])
def add_order_line(
    order_line_data: schemas.OrderLineIn,
    db: db_dep,
):
    try:
        order_line_instance = create_object(order_line_data, models.OrderLine, db)

        return schemas.OrderLineOut(
            detail="Order line created successfully",
            status_code=status.HTTP_201_CREATED,
            **order_line_instance.__dict__,
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.get("/", response_model=schemas.OrderLinesOut, dependencies=[roles_allowed])
def get_all_order_lines(db: db_dep, paginations_params: pagination_dep):
    try:

        data = get_all_objects(models.OrderLine, db, paginations_params)

        return schemas.OrderLinesOut(
            detail="Order lines retrieved successfully",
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
    "/{order_line_id}",
    response_model=schemas.OrderLineOut,
    dependencies=[roles_allowed],
)
def get_order_line_by_id(order_line_id: int, db: db_dep):
    try:
        stored_order_line = retreive_order_line(order_line_id, db)

        return schemas.OrderLineOut(
            detail="Order line retrieved successfully",
            status_code=status.HTTP_200_OK,
            **stored_order_line.__dict__,
        )
    except Exception as e:
        add_error(e, db)
        return schemas.OurBaseModelOut(
            detail=get_error_message(e, error_keys),
            status_code=status.HTTP_400_BAD_REQUEST,
        )
