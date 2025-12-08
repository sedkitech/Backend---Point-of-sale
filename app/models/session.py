from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import Enum as SqlEnum
from sqlalchemy import ForeignKey
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy.orm import relationship

from app import enums
from app import models


class Session(models.Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True)
    employee_id = Column(
        Integer, ForeignKey("employees.id", ondelete="cascade"), nullable=False
    )
    opened_at = Column(DateTime(timezone=True), server_default=func.now())
    closed_at = Column(DateTime(timezone=True), nullable=True)

    status = Column(
        SqlEnum(enums.SessionStatus), nullable=False, default=enums.SessionStatus.Opened
    )

    employee = relationship(
        "Employee", foreign_keys=[employee_id], back_populates="session", lazy="joined"
    )

    order = relationship("Order", back_populates="session", lazy="joined")
