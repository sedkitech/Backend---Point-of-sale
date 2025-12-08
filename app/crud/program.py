from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .globalCrud import get_object_by_id
from app.models import Program


def retreive_program(program_id: int, db: Session):

    stored_program = get_object_by_id(program_id, Program, db)

    if not stored_program:
        raise SQLAlchemyError("programs_pkey")

    return stored_program
