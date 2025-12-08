from sqlalchemy import Column
from sqlalchemy import Enum as SqlEnum
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import VARCHAR
from sqlalchemy.orm import relationship

from app import enums
from app import models


class ProgramItem(models.Base):
    __tablename__ = "program_items"

    id = Column(Integer, primary_key=True)
    code = Column(VARCHAR(255), nullable=True)
    status = Column(SqlEnum(enums.Status), nullable=True, default=enums.Status.Active)
    program_id = Column(
        Integer, ForeignKey("programs.id", ondelete="cascade"), nullable=True
    )
    order_id = Column(
        Integer, ForeignKey("orders.id", ondelete="cascade"), nullable=True
    )

    program = relationship(
        "Program",
        foreign_keys=[program_id],
        back_populates="program_item",
        lazy="joined",
    )

    order = relationship(
        "Order", foreign_keys=[order_id], back_populates="program_item", lazy="joined"
    )
