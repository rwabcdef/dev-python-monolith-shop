from decimal import Decimal

import pytest

from app.models import CurrentUser, OrderCreate, OrderLineIn
from app.services.customer_service import CustomerService
from app.services.errors import BusinessRuleError, NotFoundError
from app.services.order_service import OrderService
from tests.unit.fakes import FakeCustomerRepository, FakeOrderRepository, FakeProductRepository

ALICE = CurrentUser(sub="kc-alice", username="alice", email="alice@shop.local")
BOB = CurrentUser(sub="kc-bob", username="bob", email="bob@shop.local")
ADMIN = CurrentUser(sub="kc-admin", username="admin", email="admin@shop.local", is_admin=True)


@pytest.fixture
def env():
    products = FakeProductRepository()
    customers = FakeCustomerRepository()
    customers.add("alice@shop.local", address="1 Alice Road")
    customers.add("bob@shop.local", address="2 Bob Road")
    orders = FakeOrderRepository(products)
    svc = OrderService(orders, products, CustomerService(customers), number_factory=lambda: "ORD-TEST")
    return svc, products, orders


def order_of(*lines, address=None):
    return OrderCreate(
        items=[OrderLineIn(ORI_PRD_Id=p, ORI_Quantity=q) for p, q in lines],
        ORD_ShipAddress=address,
    )


def test_place_order_takes_stock_and_totals(env):
    svc, products, _ = env
    mug = products.add("Mug", "9.50", stock=10)
    pen = products.add("Pen", "1.25", stock=5)

    order = svc.place_order(ALICE, order_of((mug.PRD_Id, 2), (pen.PRD_Id, 4)))

    assert order.ORD_Status == "Pending"
    assert order.ORD_Total == Decimal("24.00")
    assert order.ORD_ShipAddress == "1 Alice Road"  # from the customer profile
    assert [i.ORI_Quantity for i in order.items] == [2, 4]
    assert products.rows[mug.PRD_Id].PRD_Stock == 8
    assert products.rows[pen.PRD_Id].PRD_Stock == 1


def test_duplicate_lines_are_merged(env):
    svc, products, _ = env
    mug = products.add("Mug", "5", stock=10)
    order = svc.place_order(ALICE, order_of((mug.PRD_Id, 1), (mug.PRD_Id, 2)))
    assert len(order.items) == 1 and order.items[0].ORI_Quantity == 3


def test_insufficient_stock_is_rejected(env):
    svc, products, _ = env
    mug = products.add("Mug", "5", stock=1)
    with pytest.raises(BusinessRuleError, match="Not enough stock"):
        svc.place_order(ALICE, order_of((mug.PRD_Id, 2)))


def test_inactive_product_cannot_be_ordered(env):
    svc, products, _ = env
    old = products.add("Old", "5", stock=5, active=False)
    with pytest.raises(BusinessRuleError, match="not available"):
        svc.place_order(ALICE, order_of((old.PRD_Id, 1)))


def test_new_customer_without_address_must_supply_one(env):
    svc, products, _ = env
    mug = products.add("Mug", "5", stock=5)
    newbie = CurrentUser(sub="kc-new", username="new", email="new@shop.local")
    with pytest.raises(BusinessRuleError, match="shipping address"):
        svc.place_order(newbie, order_of((mug.PRD_Id, 1)))
    order = svc.place_order(newbie, order_of((mug.PRD_Id, 1), address="9 New St"))
    assert order.ORD_ShipAddress == "9 New St"


def test_cancel_restocks(env):
    svc, products, _ = env
    mug = products.add("Mug", "5", stock=5)
    order = svc.place_order(ALICE, order_of((mug.PRD_Id, 3)))
    cancelled = svc.cancel(ALICE, order.ORD_Id)
    assert cancelled.ORD_Status == "Cancelled"
    assert products.rows[mug.PRD_Id].PRD_Stock == 5


def test_status_lifecycle(env):
    svc, products, _ = env
    mug = products.add("Mug", "5", stock=5)
    order = svc.place_order(ALICE, order_of((mug.PRD_Id, 1)))

    assert svc.pay(ALICE, order.ORD_Id).ORD_Status == "Paid"
    assert svc.change_status(order.ORD_Id, "Shipped").ORD_Status == "Shipped"
    with pytest.raises(BusinessRuleError, match="cannot go from Shipped to Cancelled"):
        svc.cancel(ALICE, order.ORD_Id)
    assert svc.change_status(order.ORD_Id, "Delivered").ORD_Status == "Delivered"


def test_customers_cannot_see_each_others_orders(env):
    svc, products, _ = env
    mug = products.add("Mug", "5", stock=5)
    order = svc.place_order(ALICE, order_of((mug.PRD_Id, 1)))

    with pytest.raises(NotFoundError):
        svc.get_for_user(BOB, order.ORD_Id)
    assert svc.get_for_user(ADMIN, order.ORD_Id).ORD_Id == order.ORD_Id
    assert svc.list_mine(BOB) == []
