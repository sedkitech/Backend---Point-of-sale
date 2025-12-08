from fastapi import APIRouter
from fastapi import Depends
from fastapi import status

from app import models
from app import schemas
from app.crud import create_object
from app.crud import get_all_objects
from app.crud import get_all_objects_by_name
from app.crud import remove_category
from app.crud import retreive_category
from app.crud import update_category
from app.dependencies import db_dep
from app.dependencies import pagination_dep
from app.dependencies import role_checker
from app.utils import add_error
from app.utils import get_error_message


router = APIRouter()

roles_allowed = Depends(role_checker(["Superuser", "InventoryManager"]))

roles_allowed_for_view_stock_and_categories = Depends(
    role_checker(["Superuser", "InventoryManager", "Vendor"])
)


error_keys = {
    "categories_pkey": "Invalid category id",
    "category_has_products": "Cannot delete category. It contains associated products. Please remove all products from the category before attempting deletion.",
}


@router.post("/", response_model=schemas.CategoryOut, dependencies=[roles_allowed])
def add_category(
    category_data: schemas.CategoryIn,
    db: db_dep,
):
    try:
        category_instance = create_object(category_data, models.Category, db)

        return schemas.CategoryOut(
            **category_instance.__dict__,
            detail="Category created successfully",
            status_code=status.HTTP_201_CREATED,
        )

    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.patch(
    "/{category_id}", response_model=schemas.CategoryOut, dependencies=[roles_allowed]
)
def edit_category(
    category_id: int,
    category_data: schemas.CategoryIn,
    db: db_dep,
):

    try:
        stored_category = update_category(category_id, category_data, db)

        return schemas.CategoryOut(
            **stored_category.__dict__,
            detail="Category updated successfully",
            status_code=status.HTTP_201_CREATED,
        )
    except Exception as e:
        db.rollback()
        add_error(e, db)
        return schemas.OurBaseModelOut(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=get_error_message(e, error_keys),
        )


@router.get(
    "/search_by_name",
    response_model=schemas.CategoriesOut,
    dependencies=[roles_allowed_for_view_stock_and_categories],
)
def get_categories_by_name(
    category_name: str, db: db_dep, paginations_params: pagination_dep
):

    try:
        data = get_all_objects_by_name(
            category_name, models.Category, db, paginations_params
        )

        return schemas.CategoriesOut(
            detail="Categories retrieved successfully",
            status_code=status.HTTP_200_OK,
            page_number=data.get("page_number"),
            page_size=data.get("page_size"),
            total_pages=data.get("total_pages"),
            total_records=data.get("total_records"),
            list=data.get("stored_list"),
        )
    except Exception as e:
        add_error(e, db)
        return schemas.OurBaseModelOut(
            detail="Could not retrive categories list", status_code=status.HTTP_200_OK
        )


@router.get(
    "/",
    response_model=schemas.CategoriesOut,
    dependencies=[roles_allowed_for_view_stock_and_categories],
)
def get_all_categories(db: db_dep, paginations_params: pagination_dep):
    try:
        data = get_all_objects(models.Category, db, paginations_params)

        return schemas.CategoriesOut(
            detail="Categories retrieved successfully",
            status_code=status.HTTP_200_OK,
            page_number=data.get("page_number"),
            page_size=data.get("page_size"),
            total_pages=data.get("total_pages"),
            total_records=data.get("total_records"),
            list=data.get("stored_list"),
        )
    except Exception as e:
        add_error(e, db)
        return schemas.OurBaseModelOut(
            detail=get_error_message(e, error_keys),
            status_code=status.HTTP_400_BAD_REQUEST,
        )


@router.get(
    "/{category_id}",
    response_model=schemas.CategoryOut,
    dependencies=[roles_allowed_for_view_stock_and_categories],
)
def get_category_by_id(
    category_id: int,
    db: db_dep,
):
    try:

        stored_category = retreive_category(category_id, db)

        return schemas.CategoryOut(
            detail="Category retrieved successfully",
            status_code=status.HTTP_200_OK,
            **stored_category.__dict__,
        )
    except Exception as e:
        add_error(e, db)
        return schemas.OurBaseModelOut(
            detail=get_error_message(e, error_keys),
            status_code=status.HTTP_400_BAD_REQUEST,
        )


@router.delete(
    "/{category_id}",
    response_model=schemas.OurBaseModelOut,
    dependencies=[roles_allowed],
)
def delete_category(
    category_id: int,
    db: db_dep,
):
    try:
        remove_category(category_id, db)

        return schemas.OurBaseModelOut(
            detail="Category deleted succcessfully",
            status_code=status.HTTP_204_NO_CONTENT,
        )

    except Exception as e:
        add_error(e, db)
        return schemas.OurBaseModelOut(
            detail=get_error_message(e, error_keys),
            status_code=status.HTTP_400_BAD_REQUEST,
        )
