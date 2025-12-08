from sqlalchemy import CheckConstraint
from sqlalchemy import Column
from sqlalchemy import Date
from sqlalchemy import DateTime
from sqlalchemy import Enum as SqlEnum
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import VARCHAR
from sqlalchemy.orm import relationship

from app import enums
from app import models


class Employee(models.Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True)
    first_name = Column(VARCHAR(50), nullable=False)
    last_name = Column(VARCHAR(50), nullable=False)
    email = Column(VARCHAR(50), unique=True, nullable=False)
    password = Column(VARCHAR(255), nullable=True)
    number = Column(VARCHAR(9), nullable=False, unique=True)
    address = Column(String, nullable=True)
    gender = Column(SqlEnum(enums.Gender), nullable=False)
    phone_number = Column(VARCHAR(20), nullable=True)
    birth_date = Column(Date, nullable=True)
    contract_type = Column(SqlEnum(enums.ContractType), nullable=False)
    cnss_number = Column(VARCHAR(12), nullable=True)
    account_status = Column(
        SqlEnum(enums.AccountStatus),
        nullable=False,
        default=enums.AccountStatus.Inactive,
    )

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    session = relationship("Session", back_populates="employee", lazy="joined")
    reset_password = relationship(
        "ResetPassword", back_populates="employee", lazy="joined"
    )
    employee_role = relationship(
        "EmployeeRole", back_populates="employee", lazy="joined"
    )

    __table_args__ = (
        CheckConstraint(
            "(contract_type IN ('Cdi','Cdd') AND cnss_number IS NOT NULL AND cnss_number ~ '^[0-9]{8}-[0-9]{2}$') OR (contract_type IN ('Sivp','Apprenti') AND (cnss_number IS NULL OR cnss_number  ~ '^[0-9]{8}-[0-9]{2}$') )",
            name="ck_employees_cnss_number",
        ),
    )
