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


class AccountActivation(models.Base):
    __tablename__ = "account_activations"

    id = Column(Integer, primary_key=True)
    employee_id = Column(
        Integer, ForeignKey("employees.id", ondelete="cascade"), nullable=False
    )
    email = Column(VARCHAR(50), unique=True, nullable=False)
    token = Column(VARCHAR(255), nullable=False)
    status = Column(SqlEnum(enums.TokenStatus), nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    employee = relationship("Employee", foreign_keys=[employee_id], lazy="joined")
