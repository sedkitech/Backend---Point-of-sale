from sqlalchemy import ARRAY
from sqlalchemy import Column
from sqlalchemy import Enum as SqlEnum
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy.orm import relationship

from app import enums
from app import models


class EmployeeRole(models.Base):
    __tablename__ = "employee_roles"

    id = Column(Integer, primary_key=True)
    role = Column(ARRAY(SqlEnum(enums.RoleType)), nullable=False)

    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="cascade"))
    employee = relationship(
        "Employee",
        foreign_keys=[employee_id],
        back_populates="employee_role",
        lazy="joined",
    )
