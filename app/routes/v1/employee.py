from fastapi import APIRouter
from fastapi import Depends
from fastapi import status

from app import models
from app import schemas
from app.crud import create_employee
from app.crud import disable_employee
from app.crud import modify_employee
from app.crud import retreive_all_employees
from app.crud import retreive_employee
from app.crud import retreive_employee_by_name
from app.dependencies import current_user_dep
from app.dependencies import db_dep
from app.dependencies import pagination_dep
from app.dependencies import role_checker
from app.utils import add_error
from app.utils import get_error_message


router = APIRouter()
roles_allowed = Depends(role_checker(["Superuser", "Admin"]))
roles_allowed_for_modify_employee = Depends(
    role_checker(["Superuser", "Admin", "InventoryManager", "Vendor"])
)

error_keys = {
    "ck_employees_cnss_number": "cnss number mandatory for cdd and cdi contracts and composed of 8digits-2digits or must be null or having 8digits-2digits ",
    "employees_email_key": "Email already used",
    "employees_pkey": "Invalid employee id",
    "employees_number_key": "Employee number already exists",
    "employee_roles_pkey": "Invalid employee_role id",
    "employee_roles_employee_id_fkey": "Invalid employee id",
    "account_activations_email_key": "Email already activated",
    "account_activations_employee_id_fkey": "Invalid employee id",
    "account_activations_pkey": "Invalid account_activations id",
    "jwt_blacklists_pkey": "Invalid jwt_blacklists id",
    "Password must match!": "Password must match!",
    "Incorrect password. Please try again.": "Incorrect password. Please try again.",
    "You cannot use your current password.": "Oops! You can't use the same password. Please try a different one.",
    "Please verify your password and try again.": "Please verify your password and try again.",
    "Please verify your email and try again.": "Please verify your email and try again.",
    "value too long": "The Number cannot exceed 9 characters",
    "Access denied.": "Your account does not have the necessary permissions to view this content.",
}


@router.post("/", response_model=schemas.EmployeeOut, dependencies=[roles_allowed])
async def add_employee(
    employee_data: schemas.EmployeeIn,
    db: db_dep,
):
    try:

        data = await create_employee(employee_data, db)

        employee_instance = data.get("employee_instance")
        roles = data.get("roles")

        return schemas.EmployeeOut(
            **employee_instance.__dict__,
            roles=roles,
            status_code=status.HTTP_201_CREATED,
            detail="Employee created successfully",
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)

        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.patch(
    "/{employee_id}",
    response_model=schemas.EmployeeOut,
    dependencies=[roles_allowed_for_modify_employee],
)
async def update_employee(
    employee_id: int,
    employee_data: schemas.EditEmployee,
    db: db_dep,
    current_user: current_user_dep,
):
    try:
        data = await modify_employee(employee_id, employee_data, db, current_user)

        stored_employee = data.get("stored_employee")
        employee_roles = data.get("employee_roles")

        return schemas.EmployeeOut(
            **{k: v for k, v in stored_employee.__dict__.items() if k != "roles"},
            roles=employee_roles,
            status_code=status.HTTP_200_OK,
            detail="Employee updated successfully",
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.put(
    "/desactivate/{employee_id}",
    response_model=schemas.OurBaseModelOut,
    dependencies=[roles_allowed],
)
def desactivate_employee(
    employee_id: int,
    db: db_dep,
):
    try:
        disable_employee(employee_id, db)

        return schemas.OurBaseModelOut(
            status_code=status.HTTP_200_OK, detail="Employee desactivated successfully"
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


def employee_out(employee):
    employee_role = employee.employee_role[0].role
    user = employee
    return schemas.EmployeeOut(
        **user.__dict__,
        roles=employee_role,
        status_code=status.HTTP_200_OK,
        detail="User retrieved successfully",
    )


@router.get("/", response_model=schemas.EmployeesOut, dependencies=[roles_allowed])
def get_all_employees(db: db_dep, paginations_params: pagination_dep):
    try:
        data = retreive_all_employees(models.Employee, db, paginations_params)

        return schemas.EmployeesOut(
            status_code=status.HTTP_200_OK,
            detail="Employees retrieved successfully",
            page_number=data.get("page_number"),
            page_size=data.get("page_size"),
            total_pages=data.get("total_pages"),
            total_records=data.get("total_records"),
            list=data.get("stored_list"),
        )
    except Exception as e:
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.get(
    "/search_by_name", response_model=schemas.EmployeesOut, dependencies=[roles_allowed]
)
def get_employees_by_name(name: str, db: db_dep, paginations_params: pagination_dep):
    try:
        data = retreive_employee_by_name(name, db, paginations_params)

        return schemas.EmployeesOut(
            status_code=status.HTTP_200_OK,
            detail="Employees retrieved successfully",
            page_number=data.get("page_number"),
            page_size=data.get("page_size"),
            total_pages=data.get("total_pages"),
            total_records=data.get("total_records"),
            list=data.get("stored_list"),
        )
    except Exception as e:
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.get(
    "/{employee_id}", response_model=schemas.EmployeeOut, dependencies=[roles_allowed]
)
def get_employee_by_id(
    employee_id: int,
    db: db_dep,
):
    try:
        data = retreive_employee(employee_id, db)

        stored_employee = data.get("stored_employee")
        employee_role = data.get("employee_role")

        return schemas.EmployeeOut(
            **stored_employee.__dict__,
            roles=employee_role,
            status_code=status.HTTP_200_OK,
            detail="Employees retrieved successfully",
        )
    except Exception as e:
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )
