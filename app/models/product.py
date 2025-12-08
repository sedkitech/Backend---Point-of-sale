from sqlalchemy import Column
from sqlalchemy import Float
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import VARCHAR
from sqlalchemy.orm import relationship

from app import models


class Product(models.Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(VARCHAR(50), nullable=False)
    description = Column(VARCHAR(255), nullable=False)
    unit_price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)
    image_link = Column(VARCHAR(255), nullable=True)

    category_id = Column(Integer, ForeignKey("categories.id", ondelete="cascade"))

    order_line = relationship("OrderLine", back_populates="product", lazy="joined")
    price_list_line = relationship(
        "PriceListLine", back_populates="product", lazy="joined"
    )
    program_buy = relationship(
        "Program",
        foreign_keys="[Program.product_buy_id]",
        back_populates="product_buy",
        lazy="joined",
    )
    program_get = relationship(
        "Program",
        foreign_keys="[Program.product_get_id]",
        back_populates="product_get",
        lazy="joined",
    )

    category = relationship(
        "Category", foreign_keys=[category_id], back_populates="product", lazy="joined"
    )
