from typing import Annotated

from fastapi import Depends


class PaginationParams:
    def __init__(self, page_number: int = 1, page_size: int = 10):
        self.page_number = page_number
        self.page_size = page_size


# pagination_dep = Annotated[dict, Depends(utils.pagination_params)]
pagination_dep = Annotated[PaginationParams, Depends()]
