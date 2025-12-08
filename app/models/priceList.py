from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import VARCHAR
from sqlalchemy.orm import relationship

from app import models


class PriceList(models.Base):
    __tablename__ = "price_lists"

    id = Column(Integer, primary_key=True)
    name = Column(VARCHAR(50), nullable=False)
    description = Column(VARCHAR(255), nullable=False)

    price_list_line = relationship(
        "PriceListLine", back_populates="price_list", lazy="joined"
    )

    customer = relationship("Customer", back_populates="price_list", lazy="joined")

    order = relationship("Order", back_populates="price_list", lazy="joined")
