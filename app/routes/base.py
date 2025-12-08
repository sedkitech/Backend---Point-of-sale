from fastapi import APIRouter

from app.routes import v1

routes = APIRouter()

routes.include_router(v1.auth.router, prefix="/auth", tags=["Authentication"])
routes.include_router(v1.employee.router, prefix="/employees", tags=["Employees"])
routes.include_router(v1.category.router, prefix="/categories", tags=["Categories"])
routes.include_router(v1.product.router, prefix="/products", tags=["Products"])
routes.include_router(v1.customer.router, prefix="/customers", tags=["Customers"])
routes.include_router(v1.order.router, prefix="/orders", tags=["Orders"])
routes.include_router(v1.orderLine.router, prefix="/orderlines", tags=["Order lines"])
routes.include_router(v1.priceList.router, prefix="/priceLists", tags=["PriceLists"])
routes.include_router(
    v1.priceListLine.router, prefix="/pricelistlines", tags=["Pricelist lines"]
)
routes.include_router(v1.program.router, prefix="/programs", tags=["Programs"])
routes.include_router(
    v1.programItem.router, prefix="/programitems", tags=["Program items"]
)
routes.include_router(v1.session.router, prefix="/sessions", tags=["sessions"])
