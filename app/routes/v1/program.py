from fastapi import APIRouter
from fastapi import Depends
from fastapi import status

from app import models
from app import schemas
from app.crud import create_object
from app.crud import get_all_objects
from app.crud import retreive_program
from app.dependencies import db_dep
from app.dependencies import pagination_dep
from app.dependencies import role_checker
from app.utils import add_error
from app.utils import get_error_message

router = APIRouter()

roles_allowed = Depends(role_checker(["Superuser", "Admin"]))

error_keys = {
    "programs_pkey": "Invalid Program id",
    "programs_product_buy_id_fkey": "Invalid product to buy id",
    "programs_product_get_id_fkey": "Invalid product to get id",
    "ck_programs_program_type": "For program type = Coupon: discount must be non-null, and both product_buy_id and product_get_id must be null. For program type = BuyXgetY: discount must be null, and both product_buy_id and product_get_id must be non-null. ",
    "ck_programs_start_date_lte_end_date": "Invalid date",
}


@router.post("/", response_model=schemas.ProgramOut, dependencies=[roles_allowed])
def add_program(
    program_data: schemas.ProgramIn,
    db: db_dep,
):
    try:
        program_instance = create_object(program_data, models.Program, db)

        return schemas.ProgramOut(
            **program_instance.__dict__,
            detail="Program created successfully",
            status_code=status.HTTP_201_CREATED,
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.get("/", response_model=schemas.ProgramsOut, dependencies=[roles_allowed])
def get_all_programs(db: db_dep, paginations_params: pagination_dep):
    try:
        data = get_all_objects(models.Program, db, paginations_params)

        return schemas.ProgramsOut(
            detail="Program lists retrieved successfully",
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
    "/{program_id}", response_model=schemas.ProgramOut, dependencies=[roles_allowed]
)
def get_program_by_id(program_id: int, db: db_dep):
    try:
        stored_program = retreive_program(program_id, db)

        return schemas.ProgramOut(
            detail="Program list retrieved successfully",
            status_code=status.HTTP_200_OK,
            **stored_program.__dict__,
        )
    except Exception as e:
        add_error(e, db)
        return schemas.OurBaseModelOut(
            detail=get_error_message(e, error_keys),
            status_code=status.HTTP_400_BAD_REQUEST,
        )
