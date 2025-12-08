from fastapi import APIRouter
from fastapi import Depends
from fastapi import status

from app import models
from app import schemas
from app.crud import create_object
from app.crud import get_all_objects
from app.crud import retreive_order
from app.crud import retreive_orders_by
from app.dependencies import current_user_dep
from app.dependencies import db_dep
from app.dependencies import pagination_dep
from app.dependencies import role_checker
from app.models import Order
from app.utils import add_error
from app.utils import get_error_message


router = APIRouter()

roles_allowed = Depends(role_checker(["Superuser", "Vendor"]))


error_keys = {
    "orders_pkey": "Invalid order id",
    "orders_price_list_id_fkey": "Invalid price list id",
    "orders_session_id_fkey": "Invalid session id",
    "orders_customer_id_fkey": "Invalid customer id",
    "order_Ref": "Invalid order ref",
    "order_Ref": "Invalid order ref",
    "order_Ref": "Invalid order ref",
    "order_Ref": "Invalid order ref",
    "sessions_pkey": "Invalid session id",
    "session_employee_restricted": "Not authorized to see this",
}


@router.post("/", response_model=schemas.OrderOut, dependencies=[roles_allowed])
def add_orders(
    order_data: schemas.OrderIn,
    db: db_dep,
):
    try:
        order_instance = create_object(order_data, Order, db)

        return schemas.OrderOut(
            detail="Order created successfully",
            status_code=status.HTTP_201_CREATED,
            **order_instance.__dict__,
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.get(
    "/search_by", response_model=schemas.OrdersOut, dependencies=[roles_allowed]
)
def get_orders_searched_by(
    db: db_dep,
    current_user: current_user_dep,
    paginations_params: pagination_dep,
    order_Ref: int | None = None,
    session_id: int | None = None,
    receipt_number: str | None = None,
    employee_name: str | None = None,
):

    try:

        data = retreive_orders_by(
            db,
            current_user,
            paginations_params,
            order_Ref,
            session_id,
            receipt_number,
            employee_name,
        )

        return schemas.OrdersOut(
            detail="Orders retrieved successfully",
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


@router.get("/", response_model=schemas.OrdersOut, dependencies=[roles_allowed])
def get_all_orders(db: db_dep, paginations_params: pagination_dep):
    try:
        data = get_all_objects(models.Order, db, paginations_params)

        return schemas.OrdersOut(
            detail="Order  retrieved successfully",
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
    "/{order_id}", response_model=schemas.OrderOut, dependencies=[roles_allowed]
)
def get_order_by_id(order_id: int, db: db_dep):
    try:

        stored_order = retreive_order(order_id, db)

        return schemas.OrderOut(
            detail="Order retrieved successfully",
            status_code=status.HTTP_200_OK,
            **stored_order.__dict__,
        )
    except Exception as e:
        add_error(e, db)
        return schemas.OurBaseModelOut(
            detail=get_error_message(e, error_keys),
            status_code=status.HTTP_400_BAD_REQUEST,
        )
