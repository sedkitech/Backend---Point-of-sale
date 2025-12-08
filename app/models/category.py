from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import VARCHAR
from sqlalchemy.orm import relationship

from app import models


class Category(models.Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    name = Column(VARCHAR(50), nullable=False)
    description = Column(VARCHAR(255), nullable=False)
    icon_name = Column(VARCHAR(255), nullable=True)

    product = relationship("Product", back_populates="category", lazy="joined")
