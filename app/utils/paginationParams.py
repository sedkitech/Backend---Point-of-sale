def pagination_params(page_number: int = 1, page_size: int = 10):
    return {"page_number": page_number, "page_size": page_size}


# using class over a dict to get the auto complete:
# .page_number over .get("page_number")
class PaginationParams:
    def __init__(self, page_number: int = 1, page_size: int = 10):
        self.page_number = page_number
        self.page_size = page_size
