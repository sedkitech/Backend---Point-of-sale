from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import Float
from sqlalchemy import ForeignKey
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy import VARCHAR
from sqlalchemy.orm import relationship

from app import models


class Order(models.Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True)
    number = Column(VARCHAR(10), nullable=True)
    total_price = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    price_list_id = Column(
        Integer, ForeignKey("price_lists.id", ondelete="cascade"), nullable=True
    )
    customer_id = Column(
        Integer, ForeignKey("customers.id", ondelete="cascade"), nullable=True
    )
    session_id = Column(
        Integer, ForeignKey("sessions.id", ondelete="cascade"), nullable=False
    )

    program_item = relationship("ProgramItem", back_populates="order", lazy="joined")
    order_line = relationship("OrderLine", back_populates="order", lazy="joined")

    price_list = relationship(
        "PriceList", foreign_keys=[price_list_id], back_populates="order", lazy="joined"
    )

    customer = relationship(
        "Customer", foreign_keys=[customer_id], back_populates="order", lazy="joined"
    )

    session = relationship(
        "Session", foreign_keys=[session_id], back_populates="order", lazy="joined"
    )
