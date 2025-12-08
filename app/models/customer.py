from sqlalchemy import Column
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import VARCHAR
from sqlalchemy.orm import relationship

from app import models


class Customer(models.Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True)
    name = Column(VARCHAR(50), nullable=False)
    email = Column(VARCHAR(50), nullable=True)

    price_list_id = Column(
        Integer, ForeignKey("price_lists.id", ondelete="cascade"), nullable=True
    )
    price_list = relationship(
        "PriceList",
        foreign_keys=[price_list_id],
        back_populates="customer",
        lazy="joined",
    )

    order = relationship("Order", back_populates="customer", lazy="joined")
