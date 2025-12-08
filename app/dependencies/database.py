from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app import db


db_dep = Annotated[Session, Depends(db.get_db)]
