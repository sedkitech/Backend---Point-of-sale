from sqlalchemy import CheckConstraint
from sqlalchemy import Column
from sqlalchemy import Date
from sqlalchemy import Enum as SqlEnum
from sqlalchemy import Float
from sqlalchemy import ForeignKey
from sqlalchemy import Integer
from sqlalchemy import VARCHAR
from sqlalchemy.orm import relationship

from app import enums
from app import models


class Program(models.Base):
    __tablename__ = "programs"

    id = Column(Integer, primary_key=True)
    name = Column(VARCHAR(50), nullable=False)
    description = Column(VARCHAR(255), nullable=False)
    program_type = Column(SqlEnum(enums.ProgramType), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    discount = Column(Float, nullable=True)
    item_count = Column(Integer, nullable=False)

    product_buy_id = Column(
        Integer, ForeignKey("products.id", ondelete="cascade"), nullable=True
    )
    product_get_id = Column(
        Integer, ForeignKey("products.id", ondelete="cascade"), nullable=True
    )

    program_item = relationship("ProgramItem", back_populates="program", lazy="joined")

    product_buy = relationship(
        "Product",
        foreign_keys=[product_buy_id],
        back_populates="program_buy",
        lazy="joined",
    )
    product_get = relationship(
        "Product",
        foreign_keys=[product_get_id],
        back_populates="program_get",
        lazy="joined",
    )

    __table_args__ = (
        CheckConstraint(
            "((program_type = 'Coupon' AND discount IS NOT NULL AND product_buy_id IS NULL AND product_get_id IS NULL) OR "
            "(program_type = 'BuyXgetY' AND discount IS NULL AND product_buy_id IS NOT NULL AND product_get_id IS NOT NULL))",
            name="ck_programs_program_type",
        ),
        CheckConstraint(
            "start_date <= end_date",
            name="ck_programs_start_date_lte_end_date",
        ),
    )
