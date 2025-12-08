from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String

from app import models


class JwtBlacklist(models.Base):
    __tablename__ = "jwt_blacklists"

    id = Column(Integer, primary_key=True)
    token = Column(String, nullable=False)
