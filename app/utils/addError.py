from fastapi import status
from sqlalchemy.exc import SQLAlchemyError

from app import models
from app import schemas
from app.dependencies import db_dep


def add_error(e: Exception, db: db_dep):
    try:
        error = models.Error(text=str(e))

        db.add(error)
        db.flush()
        db.commit()
        db.refresh(error)
        return schemas.ErrorOut(
            **error.__dict__,
            status=status.HTTP_201_CREATED,
            detail="Error added successfully"
        )

    except SQLAlchemyError as e:
        db.rollback()
        return schemas.ErrorOut(
            status=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )
