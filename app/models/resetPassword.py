from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import Enum as SqlEnum
from sqlalchemy import ForeignKey
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import VARCHAR
from sqlalchemy.orm import relationship

from app import enums
from app import models


class ResetPassword(models.Base):
    __tablename__ = "reset_passwords"

    id = Column(Integer, primary_key=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    email = Column(VARCHAR(50), nullable=False)
    token = Column(VARCHAR(255), nullable=False)
    status = Column(SqlEnum(enums.TokenStatus), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    employee = relationship(
        "Employee",
        foreign_keys=[employee_id],
        back_populates="reset_password",
        lazy="joined",
    )
