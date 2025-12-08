from fastapi import APIRouter
from fastapi import Depends
from fastapi import status

from app import schemas
from app.crud import create_session
from app.crud import retreive_all_sessions
from app.crud import retreive_session_by_employee_name
from app.crud import update_session
from app.dependencies import current_user_dep
from app.dependencies import db_dep
from app.dependencies import pagination_dep
from app.dependencies import role_checker
from app.utils import add_error
from app.utils import get_error_message

router = APIRouter()

roles_allowed = Depends(role_checker(["Superuser", "Vendor"]))
roles_allowed_superuser_only = Depends(role_checker(["Superuser"]))

error_keys = {
    "sessions_pkey": "Invalid session id",
    "sessions_employee_id_fkey": "Invalid employee id",
    "active_session_already_exists": "There is already an active session for this employee.",
    "session_restricted": "Not authorized to modify this session",
    "invalid_status": "Invalid status provided, check your current status and re-enter the correct status",
}


@router.post(
    "/",
    response_model=schemas.SessionOut,
    dependencies=[roles_allowed],
)
def add_session(
    db: db_dep,
    current_user: current_user_dep,
):
    try:
        new_session_instance = create_session(current_user, db)

        return schemas.SessionOut(
            detail="Session created successfully",
            status_code=status.HTTP_201_CREATED,
            **new_session_instance.__dict__,
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.patch(
    "/{session_id}", response_model=schemas.SessionOut, dependencies=[roles_allowed]
)
def edit_session(
    session_id: int,
    session_data: schemas.SessionIn,
    db: db_dep,
    current_user: current_user_dep,
):
    try:

        stored_session = update_session(session_id, session_data, db, current_user)

        return schemas.SessionOut(
            detail="Session updated successfully",
            status_code=status.HTTP_200_OK,
            **stored_session.__dict__,
        )
    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.get(
    "/search_by_name",
    response_model=schemas.SessionsOut,
    dependencies=[roles_allowed_superuser_only],
)
def get_session_by_employee_name(
    employee_name: str, db: db_dep, paginations_params: pagination_dep
):

    try:

        data = retreive_session_by_employee_name(employee_name, db, paginations_params)

        return schemas.SessionsOut(
            detail="Sessions retrieved successfully",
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
            detail="Could not retrive sessions list", status_code=status.HTTP_200_OK
        )


@router.get(
    "/",
    response_model=schemas.SessionsOut,
    dependencies=[roles_allowed],
)
def get_all_sessions(
    db: db_dep,
    current_user: current_user_dep,
    paginations_params: pagination_dep,
):
    try:

        data = retreive_all_sessions(db, current_user, paginations_params)

        return schemas.SessionsOut(
            detail="Sessions retrieved successfully",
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
