from fastapi import APIRouter, Depends, Query, status

from app.api.auth import get_optional_user, require_admin
from app.api.deps import product_service
from app.models import CurrentUser, PagedResult, Product, ProductIn, ProductSort
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("", response_model=PagedResult[Product])
def search_products(
    categoryId: int | None = None,
    search: str | None = Query(default=None, max_length=100),
    page: int = Query(default=1, ge=1),
    pageSize: int = Query(default=12, ge=1, le=100),
    sort: ProductSort = "name",
    includeInactive: bool = Query(default=False, description="Admins only"),
    user: CurrentUser | None = Depends(get_optional_user),
    svc: ProductService = Depends(product_service),
):
    return svc.search(
        category_id=categoryId,
        search=search,
        page=page,
        page_size=pageSize,
        sort=sort,
        include_inactive=includeInactive and user is not None and user.is_admin,
    )


@router.get("/{prd_id}", response_model=Product)
def get_product(
    prd_id: int,
    user: CurrentUser | None = Depends(get_optional_user),
    svc: ProductService = Depends(product_service),
):
    return svc.get(prd_id, include_inactive=user is not None and user.is_admin)


@router.post("", response_model=Product, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(require_admin)])
def create_product(data: ProductIn, svc: ProductService = Depends(product_service)):
    return svc.create(data)


@router.put("/{prd_id}", response_model=Product, dependencies=[Depends(require_admin)])
def update_product(prd_id: int, data: ProductIn, svc: ProductService = Depends(product_service)):
    return svc.update(prd_id, data)


@router.delete("/{prd_id}", status_code=status.HTTP_204_NO_CONTENT,
               dependencies=[Depends(require_admin)])
def delete_product(prd_id: int, svc: ProductService = Depends(product_service)):
    svc.delete(prd_id)
