from fastapi import APIRouter, Depends

from app.api.auth import get_current_user, require_admin
from app.api.deps import customer_service
from app.models import CurrentUser, Customer, CustomerUpdate
from app.services.customer_service import CustomerService

router = APIRouter(tags=["Customers"])


@router.get("/me", response_model=Customer, summary="The caller's customer profile")
def get_me(
    user: CurrentUser = Depends(get_current_user),
    svc: CustomerService = Depends(customer_service),
):
    return svc.get_or_create_for_user(user)


@router.put("/me", response_model=Customer)
def update_me(
    data: CustomerUpdate,
    user: CurrentUser = Depends(get_current_user),
    svc: CustomerService = Depends(customer_service),
):
    return svc.update_for_user(user, data)


@router.get("/me/token", response_model=CurrentUser, summary="What the API read from your token")
def get_token_info(user: CurrentUser = Depends(get_current_user)):
    return user


@router.get("/customers", response_model=list[Customer], dependencies=[Depends(require_admin)])
def list_customers(svc: CustomerService = Depends(customer_service)):
    return svc.list()


@router.get("/customers/{cus_id}", response_model=Customer, dependencies=[Depends(require_admin)])
def get_customer(cus_id: int, svc: CustomerService = Depends(customer_service)):
    return svc.get(cus_id)
