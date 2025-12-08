from fastapi import APIRouter
from fastapi import Depends
from fastapi import status

from app import models
from app import schemas
from app.crud import create_object
from app.crud import get_all_objects
from app.crud import get_all_objects_by_name
from app.crud import remove_customer
from app.crud import retreive_customer
from app.crud import update_customer
from app.dependencies import db_dep
from app.dependencies import pagination_dep
from app.dependencies import role_checker
from app.utils import add_error
from app.utils import get_error_message

router = APIRouter()

roles_allowed = Depends(role_checker(["Superuser", "Admin", "Vendor"]))


error_keys = {
    "customers_pkey": "Invalid customer id",
    "customers_price_list_id_fkey": "Invalid price list id",
}


@router.post("/", response_model=schemas.CustomerOut, dependencies=[roles_allowed])
def add_customer(
    customer_data: schemas.CustomerIn,
    db: db_dep,
):
    try:
        customer_instance = create_object(customer_data, models.Customer, db)

        return schemas.CustomerOut(
            detail="Customer created successfully",
            status_code=status.HTTP_201_CREATED,
            **customer_instance.__dict__,
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.patch(
    "/{customer_id}", response_model=schemas.CustomerOut, dependencies=[roles_allowed]
)
def edit_customer(
    customer_id: int,
    customer_data: schemas.CustomerIn,
    db: db_dep,
):
    try:
        stored_customer = update_customer(customer_id, customer_data, db)

        return schemas.CustomerOut(
            detail="Customer updated successfully",
            status_code=status.HTTP_200_OK,
            **stored_customer.__dict__,
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.get(
    "/search_by_name", response_model=schemas.CustomersOut, dependencies=[roles_allowed]
)
def get_customers_by_name(
    customer_name: str, db: db_dep, paginations_params: pagination_dep
):

    try:

        data = get_all_objects_by_name(
            customer_name, models.Customer, db, paginations_params
        )

        return schemas.CustomersOut(
            detail="Customers retrieved successfully",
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
            detail="Could not retrive Customers list", status_code=status.HTTP_200_OK
        )


@router.get("/", response_model=schemas.CustomersOut, dependencies=[roles_allowed])
def get_all_customers(db: db_dep, paginations_params: pagination_dep):
    try:

        data = get_all_objects(models.Customer, db, paginations_params)

        return schemas.CustomersOut(
            detail="Customers retrieved successfully",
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
    "/{customer_id}", response_model=schemas.CustomerOut, dependencies=[roles_allowed]
)
def get_customer_by_id(
    customer_id: int,
    db: db_dep,
):
    try:

        stored_customer = retreive_customer(customer_id, db)

        return schemas.CustomerOut(
            detail="Customer retrieved successfully",
            status_code=status.HTTP_200_OK,
            **stored_customer.__dict__,
        )

    except Exception as e:
        add_error(e, db)
        return schemas.OurBaseModelOut(
            detail=get_error_message(e, error_keys),
            status_code=status.HTTP_400_BAD_REQUEST,
        )


@router.delete(
    "/{customer_id}",
    response_model=schemas.OurBaseModelOut,
    dependencies=[roles_allowed],
)
def delete_customer(
    customer_id: int,
    db: db_dep,
):
    try:
        remove_customer(customer_id, db)

        return schemas.OurBaseModelOut(
            detail="Customer deleted successfully",
            status_code=status.HTTP_204_NO_CONTENT,
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            detail=get_error_message(e, error_keys),
            status_code=status.HTTP_400_BAD_REQUEST,
        )
