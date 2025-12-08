import uuid

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .globalCrud import get_object_by_id
from app import enums
from app import models
from app.schemas import ProgramItemIn


async def create_program_item(program_item_data: ProgramItemIn, db: Session):
    stored_program_items = (
        db.query(models.ProgramItem)
        .filter(models.ProgramItem.program_id == program_item_data.program_id)
        .all()
    )
    stored_program = (
        db.query(models.Program)
        .filter(models.Program.id == program_item_data.program_id)
        .first()
    )

    if len(stored_program_items) == stored_program.item_count:
        raise SQLAlchemyError("limit_exceeded")

    fields_to_update = program_item_data.model_dump()

    # Generate a UUID and convert it to a string
    raw_uuid = uuid.uuid4().hex  # Remove dashes, get only hex characters
    # Create the desired format
    formatted_uuid = f"{raw_uuid[:4]}-{raw_uuid[4:8]}-{raw_uuid[8:12]}"

    # Update the 'code' key to the generated code
    fields_to_update["code"] = formatted_uuid

    program_item_instance = models.ProgramItem(**fields_to_update)
    db.add(program_item_instance)
    db.flush()
    db.commit()
    db.refresh(program_item_instance)

    return program_item_instance


def retreive_program_item(program_item_id: int, db: Session):

    stored_program_item = get_object_by_id(program_item_id, models.ProgramItem, db)

    if not stored_program_item:
        raise SQLAlchemyError("program_items_pkey")

    return stored_program_item


def update_program_item(
    program_item_code: str, program_item_data: ProgramItemIn, db: Session
):

    stored_program_item = (
        db.query(models.ProgramItem)
        .filter(models.ProgramItem.code == program_item_code)
        .first()
    )
    if not stored_program_item:
        raise SQLAlchemyError("invalid_code")

    if stored_program_item.status == enums.Status.Inactive:
        raise SQLAlchemyError("code_already_used")

    fields_to_update = program_item_data.model_dump(exclude_unset=True)
    for key, value in fields_to_update.items():
        setattr(stored_program_item, key, value)

    setattr(stored_program_item, "status", enums.Status.Inactive)

    db.add(stored_program_item)
    db.flush()
    db.commit()
    db.refresh(stored_program_item)

    return stored_program_item
