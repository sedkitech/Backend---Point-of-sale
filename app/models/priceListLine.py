from sqlalchemy import CheckConstraint
from sqlalchemy import Column
from sqlalchemy import Date
from sqlalchemy import Float
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy.orm import relationship

from app import models


class PriceListLine(models.Base):
    __tablename__ = "price_list_lines"

    id = Column(Integer, primary_key=True)
    new_price = Column(Float, nullable=False)
    min_quantity = Column(Integer, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)

    price_list_id = Column(Integer, ForeignKey("price_lists.id", ondelete="cascade"))
    product_id = Column(Integer, ForeignKey("products.id", ondelete="cascade"))

    product = relationship(
        "Product",
        foreign_keys=[product_id],
        back_populates="price_list_line",
        lazy="joined",
    )
    price_list = relationship(
        "PriceList",
        foreign_keys=[price_list_id],
        back_populates="price_list_line",
        lazy="joined",
    )

    __table_args__ = (
        CheckConstraint(
            "start_date <= end_date",
            name="ck_price_list_lines_start_date_lte_end_date",
        ),
    )
