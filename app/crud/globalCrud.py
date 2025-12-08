from math import ceil

from sqlalchemy.orm import Session

from app.dependencies import pagination_dep


def create_object(obj_data: type, model_name: type, db: Session):
    obj_data_dict = obj_data.model_dump()
    obj_instance = model_name(**obj_data_dict)
    db.add(obj_instance)
    db.flush()
    db.commit()
    db.refresh(obj_instance)

    return obj_instance


def get_object_by_id(object_id: int, model_name: type, db: Session):
    return db.query(model_name).filter(model_name.id == object_id).first()


def get_all_objects(model_name: type, db: Session, paginations_params: type):

    page_number = paginations_params.page_number
    page_size = paginations_params.page_size

    offset = (page_number - 1) * page_size
    query = db.query(model_name)
    stored_list = query.offset(offset).limit(page_size).all()
    total_records = query.count()
    total_pages = ceil(total_records / page_size)
    return {
        "page_number": page_number,
        "page_size": page_size,
        "total_pages": total_pages,
        "total_records": total_records,
        "stored_list": stored_list,
    }


def get_all_objects_by_name(
    object_name: str, model_name: type, db: Session, paginations_params: pagination_dep
):

    page_number = paginations_params.page_number
    page_size = paginations_params.page_size

    offset = (page_number - 1) * page_size

    name = object_name.strip().lower()

    query = db.query(model_name).filter(model_name.name.ilike(f"%{name}%"))

    stored_list = query.offset(offset).limit(page_size).all()
    total_records = query.count()
    total_pages = ceil(total_records / page_size)
    return {
        "page_number": page_number,
        "page_size": page_size,
        "total_pages": total_pages,
        "total_records": total_records,
        "stored_list": stored_list,
    }
