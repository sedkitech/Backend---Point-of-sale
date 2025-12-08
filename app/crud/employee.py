import uuid
from math import ceil

from fastapi import HTTPException
from fastapi import status
from sqlalchemy import or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .globalCrud import get_object_by_id
from app import enums
from app.models import AccountActivation
from app.models import Employee
from app.models import EmployeeRole
from app.schemas import EditEmployee
from app.schemas import EmployeeIn
from app.schemas import EmployeeOut
from app.services import send_email
from app.utils.hashing import get_password_hash
from app.utils.hashing import verify_password

from app.core import settings


async def create_employee(employee_data: EmployeeIn, db: Session):
    """
    if employee_data.password != employee_data.confirm_password:
      raise HTTPException(
      status_code=status.HTTP_400_BAD_REQUEST, detail="Password must match!"
      )

      hashed_password = get_password_hash(employee_data.password)
    """
    employee_data_dict = employee_data.model_dump()
    """
  employee_data_dict.pop("password", None)
  employee_data_dict.pop("confirm_password", None)
  """
    roles = employee_data_dict.pop("roles")

    employee_instance = Employee(
        **employee_data_dict,
        # password=hashed_password
    )
    db.add(employee_instance)
    db.flush()

    employee_role_data = {"employee_id": employee_instance.id, "role": roles}
    employee_role_instance = EmployeeRole(**employee_role_data)
    db.add(employee_role_instance)
    db.flush()

    account_activation_instance = AccountActivation(
        employee_id=employee_instance.id,
        email=employee_instance.email,
        token=uuid.uuid4(),
        status=enums.TokenStatus.Pending,
    )
    db.add(account_activation_instance)
    db.flush()

    # send email
    email_to_send = {
        "email": [employee_instance.email],
        "subject": "POS - Account Activation",
        "template_name": "account_activation.html",
        "body": {
            "first_name": employee_instance.first_name,
            "last_name": employee_instance.last_name,
            "activation_url": f"{settings.FRONTEND_URL}/auth/account_activation?token={account_activation_instance.token}",
        },
    }
    await send_email(email_to_send)

    db.commit()
    db.refresh(employee_instance)
    db.refresh(employee_role_instance)

    return {"employee_instance": employee_instance, "roles": roles}


async def modify_employee(
    employee_id: int, employee_data: EditEmployee, db: Session, current_user: type
):

    if "Superuser" in current_user.roles or "Admin" in current_user.roles:
        pass
    else:
        if employee_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Access denied."
            )

    stored_employee = get_object_by_id(employee_id, Employee, db)

    if not stored_employee:
        raise SQLAlchemyError("employees_pkey")

    if (employee_data.new_password is not None) or (
        employee_data.confirm_new_password is not None
    ):
        if employee_data.new_password != employee_data.confirm_new_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Password must match!"
            )

    if employee_data.new_password is not None:

        if "Superuser" in current_user.roles:
            pass
        else:
            # verifies if the current_password is the same as the password in db
            if not verify_password(
                employee_data.current_password, stored_employee.password
            ):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Incorrect password. Please try again.",
                )

            # verifies if the new password entred is the same password in db
            if verify_password(employee_data.new_password, stored_employee.password):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="You cannot use your current password.",
                )

            hashed_new_password = get_password_hash(employee_data.new_password)
            setattr(stored_employee, "password", hashed_new_password)

    if "Superuser" in current_user.roles:
        pass
    else:
        if employee_data.email is not None:
            if employee_data.email != stored_employee.email:
                if employee_data.current_password is None:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Please verify your password and try again.",
                    )

            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Please verify your email and try again.",
                )

            setattr(stored_employee, "email", employee_data.email)
            setattr(stored_employee, "account_status", enums.AccountStatus.Inactive)

            if employee_data.first_name is not None:
                setattr(stored_employee, "first_name", employee_data.first_name)

            if employee_data.last_name is not None:
                setattr(stored_employee, "last_name", employee_data.last_name)

            account_activation_instance = AccountActivation(
                employee_id=stored_employee.id,
                email=stored_employee.email,
                token=uuid.uuid4(),
                status=enums.TokenStatus.Pending,
            )
            db.add(account_activation_instance)
            db.flush()

            # send email
            email_to_send = {
                "email": [stored_employee.email],
                "subject": "POS - Account Activation",
                "template_name": "account_activation.html",
                "body": {
                    "first_name": stored_employee.first_name,
                    "last_name": stored_employee.last_name,
                    "activation_url": f"{settings.FRONTEND_URL}/auth/account_activation?token={account_activation_instance.token}",
                },
            }
            await send_email(email_to_send)

    employee_roles = [role for role in stored_employee.employee_role[0].role]
    fields_to_update = employee_data.model_dump(exclude_unset=True)

    for key, value in fields_to_update.items():
        setattr(stored_employee, key, value)
    db.add(stored_employee)
    db.flush()

    if "Superuser" in current_user.roles:

        if "roles" in fields_to_update:
            stored_employee_role = (
                db.query(EmployeeRole)
                .filter(EmployeeRole.employee_id == employee_id)
                .first()
            )
            if not stored_employee_role:
                raise SQLAlchemyError("employee_roles_pkey")

            employee_roles = fields_to_update.pop("roles")

            db.query(EmployeeRole).filter(
                EmployeeRole.employee_id == employee_id
            ).update({"role": employee_roles})
            db.flush()

    db.commit()
    db.refresh(stored_employee)

    return {"stored_employee": stored_employee, "employee_roles": employee_roles}


def disable_employee(employee_id: int, db: Session):

    stored_employee = get_object_by_id(employee_id, Employee, db)

    if not stored_employee:
        raise SQLAlchemyError("employees_pkey")

    db.query(Employee).filter(Employee.id == employee_id).update(
        {"account_status": enums.AccountStatus.Inactive}
    )

    db.flush()
    db.commit()


def employee_out(employee):
    employee_role = employee.employee_role[0].role
    user = employee
    return EmployeeOut(
        **user.__dict__,
        roles=employee_role,
        status_code=status.HTTP_200_OK,
        message="User retrieved successfully",
    )


def retreive_all_employees(model_name: type, db: Session, paginations_params: type):

    page_number = paginations_params.page_number
    page_size = paginations_params.page_size

    offset = (page_number - 1) * page_size
    query = db.query(model_name)
    stored_employees = query.offset(offset).limit(page_size).all()

    employees_with_roles = [employee_out(employee) for employee in stored_employees]

    total_records = query.count()
    total_pages = ceil(total_records / page_size)

    return {
        "page_number": page_number,
        "page_size": page_size,
        "total_pages": total_pages,
        "total_records": total_records,
        "stored_list": employees_with_roles,
    }


def retreive_employee_by_name(
    employee_name: str, db: Session, paginations_params: type
):
    page_number = paginations_params.page_number
    page_size = paginations_params.page_size

    offset = (page_number - 1) * page_size
    name = employee_name.strip().lower()

    query = db.query(Employee).filter(
        or_(
            Employee.first_name.ilike(f"%{name}%"),
            Employee.last_name.ilike(f"%{name}%"),
        )
    )
    stored_employees = query.offset(offset).limit(page_size).all()

    employees_with_roles = [employee_out(employee) for employee in stored_employees]
    total_records = query.count()
    total_pages = ceil(
        total_records / page_size
    )  # ceil is func rounding up a number to the nearest integer.

    return {
        "page_number": page_number,
        "page_size": page_size,
        "total_pages": total_pages,
        "total_records": total_records,
        "stored_list": employees_with_roles,
    }


def retreive_employee(employee_id: int, db: Session):

    stored_employee = get_object_by_id(employee_id, Employee, db)

    if not stored_employee:
        raise SQLAlchemyError("employees_pkey")

    employee_role = [role for role in stored_employee.employee_role[0].role]

    return {"stored_employee": stored_employee, "employee_role": employee_role}
