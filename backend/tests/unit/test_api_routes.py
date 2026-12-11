"""API-layer tests: real FastAPI routing, fake services/repositories, fake auth."""
import pytest
from fastapi.testclient import TestClient

from app.api import deps
from app.api.auth import get_optional_user
from app.main import app
from app.models import CurrentUser
from app.services.category_service import CategoryService
from app.services.customer_service import CustomerService
from app.services.order_service import OrderService
from app.services.product_service import ProductService
from tests.unit.fakes import (
    FakeCategoryRepository, FakeCustomerRepository, FakeOrderRepository, FakeProductRepository,
)

CUSTOMER = CurrentUser(sub="kc-c", username="customer1", email="customer1@shop.local")
ADMIN = CurrentUser(sub="kc-a", username="admin", email="admin@shop.local",
                    roles=["shop-admin"], is_admin=True)


@pytest.fixture
def client():
    products = FakeProductRepository()
    categories = FakeCategoryRepository(products)
    customers = FakeCustomerRepository()
    orders = FakeOrderRepository(products)
    categories.add("Books")
    products.add("Novel", "12.99", stock=3)
    customers.add("customer1@shop.local", address="22 Market Road")

    state = {"user": None}
    app.dependency_overrides = {
        get_optional_user: lambda: state["user"],
        deps.category_service: lambda: CategoryService(categories),
        deps.product_service: lambda: ProductService(products, categories),
        deps.customer_service: lambda: CustomerService(customers),
        deps.order_service: lambda: OrderService(orders, products, CustomerService(customers)),
    }
    with TestClient(app) as c:
        c.login = lambda user: state.update(user=user)
        yield c
    app.dependency_overrides = {}


def test_products_are_public_and_use_db_field_names(client):
    r = client.get("/api/products")
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 1
    assert body["items"][0]["PRD_Name"] == "Novel"
    assert body["items"][0]["PRD_Price"] == 12.99  # a JSON number, not a string


def test_orders_require_a_token(client):
    assert client.get("/api/orders").status_code == 401


def test_admin_endpoints_require_admin_role(client):
    client.login(CUSTOMER)
    assert client.post("/api/categories", json={"CAT_Name": "Toys"}).status_code == 403
    client.login(ADMIN)
    assert client.post("/api/categories", json={"CAT_Name": "Toys"}).status_code == 201


def test_place_order_and_business_errors(client):
    client.login(CUSTOMER)
    r = client.post("/api/orders", json={"items": [{"ORI_PRD_Id": 1, "ORI_Quantity": 2}]})
    assert r.status_code == 201, r.text
    assert r.json()["ORD_Total"] == 25.98

    r = client.post("/api/orders", json={"items": [{"ORI_PRD_Id": 1, "ORI_Quantity": 5}]})
    assert r.status_code == 400 and "Not enough stock" in r.json()["detail"]

    assert client.get("/api/orders/999").status_code == 404


def test_validation_errors_are_422(client):
    client.login(CUSTOMER)
    assert client.post("/api/orders", json={"items": []}).status_code == 422
