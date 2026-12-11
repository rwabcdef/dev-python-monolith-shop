from fastapi import APIRouter, Depends, status

from app.api.auth import get_current_user, require_admin
from app.api.deps import order_service
from app.models import CurrentUser, Order, OrderCreate, OrderStatus, OrderStatusUpdate
from app.services.order_service import OrderService

router = APIRouter(tags=["Orders"])


@router.get("/orders", response_model=list[Order], summary="The caller's orders")
def list_my_orders(
    user: CurrentUser = Depends(get_current_user),
    svc: OrderService = Depends(order_service),
):
    return svc.list_mine(user)


@router.get("/orders/{ord_id}", response_model=Order)
def get_order(
    ord_id: int,
    user: CurrentUser = Depends(get_current_user),
    svc: OrderService = Depends(order_service),
):
    return svc.get_for_user(user, ord_id)


@router.post("/orders", response_model=Order, status_code=status.HTTP_201_CREATED)
def place_order(
    data: OrderCreate,
    user: CurrentUser = Depends(get_current_user),
    svc: OrderService = Depends(order_service),
):
    return svc.place_order(user, data)


@router.post("/orders/{ord_id}/pay", response_model=Order, summary="Simulated payment")
def pay_order(
    ord_id: int,
    user: CurrentUser = Depends(get_current_user),
    svc: OrderService = Depends(order_service),
):
    return svc.pay(user, ord_id)


@router.post("/orders/{ord_id}/cancel", response_model=Order)
def cancel_order(
    ord_id: int,
    user: CurrentUser = Depends(get_current_user),
    svc: OrderService = Depends(order_service),
):
    return svc.cancel(user, ord_id)


@router.get("/admin/orders", response_model=list[Order], dependencies=[Depends(require_admin)])
def list_all_orders(status: OrderStatus | None = None, svc: OrderService = Depends(order_service)):
    return svc.list_all(status)


@router.put("/admin/orders/{ord_id}/status", response_model=Order,
            dependencies=[Depends(require_admin)])
def change_order_status(
    ord_id: int, data: OrderStatusUpdate, svc: OrderService = Depends(order_service)
):
    return svc.change_status(ord_id, data.ORD_Status)
