from fastapi import APIRouter
from fastapi import Depends
from fastapi import status

from app import models
from app import schemas
from app.crud import create_program_item
from app.crud import get_all_objects
from app.crud import retreive_program_item
from app.crud import update_program_item
from app.dependencies import db_dep
from app.dependencies import pagination_dep
from app.dependencies import role_checker
from app.utils import add_error
from app.utils import get_error_message

router = APIRouter()

roles_allowed = Depends(role_checker(["Superuser", "Admin"]))

roles_allowed_for_apply_discount_code = Depends(
    role_checker(["Superuser", "Admin", "Vendor"])
)


error_keys = {
    "program_items_pkey": "Invalid Program item id",
    "program_items_program_id_fkey": "Invalid program id",
    "program_items_order_id_fkey": "Invalid order id",
    "limit_exceeded": "You have reached the maximum of program items",
    "code_already_used": "Code already Used",
    "invalid_code": "Invalid code",
}


@router.post("/", response_model=schemas.ProgramItemOut, dependencies=[roles_allowed])
def add_program_item(
    program_item_data: schemas.ProgramItemIn,
    db: db_dep,
):
    try:
        program_item_instance = create_program_item(program_item_data, db)

        return schemas.ProgramItemOut(
            **program_item_instance.__dict__,
            detail="Program item created successfully",
            status_code=status.HTTP_201_CREATED,
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.patch(
    "/{program_item_code}",
    response_model=schemas.ProgramItemOut,
    dependencies=[roles_allowed_for_apply_discount_code],
)
def apply_program_item_discount_code(
    program_item_code: str,
    program_item_data: schemas.ProgramItemIn,
    db: db_dep,
):
    try:

        stored_program_item = update_program_item(
            program_item_code, program_item_data, db
        )

        return schemas.ProgramItemOut(
            **stored_program_item.__dict__,
            detail="Code applied successfully",
            status_code=status.HTTP_201_CREATED,
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.get("/", response_model=schemas.ProgramItemsOut, dependencies=[roles_allowed])
def get_all_program_items(db: db_dep, paginations_params: pagination_dep):
    try:
        data = get_all_objects(models.ProgramItem, db, paginations_params)

        return schemas.ProgramItemsOut(
            detail="Program items retrieved successfully",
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
    "/{program_item_id}",
    response_model=schemas.ProgramItemOut,
    dependencies=[roles_allowed],
)
def get_program_item_by_id(program_item_id: int, db: db_dep):
    try:

        stored_program_item = retreive_program_item(program_item_id, db)

        return schemas.ProgramItemOut(
            detail="Program item retrieved successfully",
            status_code=status.HTTP_200_OK,
            **stored_program_item.__dict__,
        )
    except Exception as e:
        add_error(e, db)
        return schemas.OurBaseModelOut(
            detail=get_error_message(e, error_keys),
            status_code=status.HTTP_400_BAD_REQUEST,
        )
