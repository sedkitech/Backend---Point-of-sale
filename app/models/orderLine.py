from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import Float
from sqlalchemy import ForeignKey
from sqlalchemy import func
from sqlalchemy import Integer
from sqlalchemy.orm import relationship

from app import models


class OrderLine(models.Base):
    __tablename__ = "order_lines"

    id = Column(Integer, primary_key=True)
    order_id = Column(
        Integer, ForeignKey("orders.id", ondelete="cascade"), nullable=False
    )
    product_id = Column(
        Integer, ForeignKey("products.id", ondelete="cascade"), nullable=False
    )
    unit_price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)
    total_price = Column(Float, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    order = relationship(
        "Order", foreign_keys=[order_id], back_populates="order_line", lazy="joined"
    )

    product = relationship(
        "Product", foreign_keys=[product_id], back_populates="order_line", lazy="joined"
    )
