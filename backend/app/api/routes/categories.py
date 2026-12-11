from fastapi import APIRouter, Depends, status

from app.api.auth import require_admin
from app.api.deps import category_service
from app.models import Category, CategoryIn
from app.services.category_service import CategoryService

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=list[Category])
def list_categories(svc: CategoryService = Depends(category_service)):
    return svc.list()


@router.get("/{cat_id}", response_model=Category)
def get_category(cat_id: int, svc: CategoryService = Depends(category_service)):
    return svc.get(cat_id)


@router.post("", response_model=Category, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(require_admin)])
def create_category(data: CategoryIn, svc: CategoryService = Depends(category_service)):
    return svc.create(data)


@router.put("/{cat_id}", response_model=Category, dependencies=[Depends(require_admin)])
def update_category(cat_id: int, data: CategoryIn, svc: CategoryService = Depends(category_service)):
    return svc.update(cat_id, data)


@router.delete("/{cat_id}", status_code=status.HTTP_204_NO_CONTENT,
               dependencies=[Depends(require_admin)])
def delete_category(cat_id: int, svc: CategoryService = Depends(category_service)):
    svc.delete(cat_id)
