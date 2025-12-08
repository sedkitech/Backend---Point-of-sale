from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import String

from app import models


class Error(models.Base):
    __tablename__ = "errors"

    id = Column(Integer, primary_key=True)
    text = Column(String, nullable=True)
    # employee_id = Column(String, ForeignKey("employees.id"), nullable = False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
