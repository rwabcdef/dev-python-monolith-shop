"""HTTP tests for the REST API (testing stack, real Keycloak tokens).

Expected numbers come from db/init/sql/seed.sql: 24 products, 1 inactive
(HOM-0005, id 16), 1 out of stock (ELE-0006, id 6).
"""
import uuid

import pytest
import requests

pytestmark = pytest.mark.api


class Api:
    def __init__(self, base_url: str, token: str | None = None):
        self.base = f"{base_url}/api"
        self.headers = {"Authorization": f"Bearer {token}"} if token else {}

    def __getattr__(self, method):  # api.get(...), api.post(...)
        def call(path, **kwargs):
            return requests.request(method.upper(), self.base + path, headers=self.headers, timeout=10, **kwargs)
        return call


@pytest.fixture
def anon(base_url):
    return Api(base_url)


@pytest.fixture
def customer(base_url, tokens):
    return Api(base_url, tokens["customer1"])


@pytest.fixture
def customer2(base_url, tokens):
    return Api(base_url, tokens["customer2"])


@pytest.fixture
def admin(base_url, tokens):
    return Api(base_url, tokens["admin"])


# ---------------------------------------------------------------- public
def test_health_reports_testing_database(anon):
    body = anon.get("/health").json()
    assert body == {"status": "ok", "env": "testing", "database": "shop_test_db"}


def test_categories(anon):
    names = [c["CAT_Name"] for c in anon.get("/categories").json()]
    assert names == ["Books", "Electronics", "Home", "Sports", "Toys"]


def test_product_list_hides_inactive_and_pages(anon):
    body = anon.get("/products", params={"pageSize": 5, "page": 2}).json()
    assert body["total"] == 23
    assert body["page"] == 2 and body["pageSize"] == 5 and len(body["items"]) == 5
    assert all(p["PRD_IsActive"] for p in body["items"])


def test_product_filter_search_and_sort(anon):
    books = anon.get("/products", params={"categoryId": 2}).json()
    assert books["total"] == 5

    found = anon.get("/products", params={"search": "keyboard"}).json()
    assert [p["PRD_Sku"] for p in found["items"]] == ["ELE-0003"]

    prices = [p["PRD_Price"] for p in anon.get("/products", params={"sort": "price_asc", "pageSize": 100}).json()["items"]]
    assert prices == sorted(prices)


def test_inactive_product_only_visible_to_admin(anon, admin):
    assert anon.get("/products/16").status_code == 404
    assert admin.get("/products/16").json()["PRD_Sku"] == "HOM-0005"
    assert admin.get("/products", params={"includeInactive": True}).json()["total"] == 24
    assert anon.get("/products", params={"includeInactive": True}).json()["total"] == 23


# ------------------------------------------------------------------ auth
def test_protected_endpoints_need_a_valid_token(anon, base_url):
    assert anon.get("/orders").status_code == 401
    bad = Api(base_url, "not-a-jwt")
    assert bad.get("/orders").status_code == 401


def test_customer_cannot_use_admin_endpoints(customer):
    assert customer.get("/customers").status_code == 403
    assert customer.post("/categories", json={"CAT_Name": "Nope"}).status_code == 403


def test_me_links_seeded_customer(customer):
    me = customer.get("/me").json()
    assert me["CUS_Id"] == 2 and me["CUS_Email"] == "customer1@shop.local"
    assert me["CUS_KeycloakId"]
    assert "shop-customer" in customer.get("/me/token").json()["roles"]


# ---------------------------------------------------------------- orders
def test_my_orders_only_contains_mine(customer, customer2):
    numbers = {o["ORD_Number"] for o in customer.get("/orders").json()}
    assert {"ORD-SEED-0001", "ORD-SEED-0002"} <= numbers
    assert "ORD-SEED-0003" not in numbers
    # Order 3 belongs to customer2: customer1 gets 404, not 403.
    assert customer.get("/orders/3").status_code == 404
    assert customer2.get("/orders/3").json()["ORD_Number"] == "ORD-SEED-0003"


def test_order_lifecycle_updates_stock(customer, anon):
    stock_before = anon.get("/products/2").json()["PRD_Stock"]

    r = customer.post("/orders", json={"items": [{"ORI_PRD_Id": 2, "ORI_Quantity": 3}]})
    assert r.status_code == 201, r.text
    order = r.json()
    assert order["ORD_Status"] == "Pending"
    assert order["ORD_Total"] == pytest.approx(3 * 39.50)
    assert order["ORD_ShipAddress"] == "22 Market Road, Leeds, LS1 4AB"
    assert anon.get("/products/2").json()["PRD_Stock"] == stock_before - 3

    paid = customer.post(f"/orders/{order['ORD_Id']}/pay").json()
    assert paid["ORD_Status"] == "Paid"

    cancelled = customer.post(f"/orders/{order['ORD_Id']}/cancel").json()
    assert cancelled["ORD_Status"] == "Cancelled"
    assert anon.get("/products/2").json()["PRD_Stock"] == stock_before


def test_out_of_stock_and_inactive_are_rejected(customer):
    r = customer.post("/orders", json={"items": [{"ORI_PRD_Id": 6, "ORI_Quantity": 1}]})
    assert r.status_code == 400 and "Not enough stock" in r.json()["detail"]
    r = customer.post("/orders", json={"items": [{"ORI_PRD_Id": 16, "ORI_Quantity": 1}]})
    assert r.status_code == 400 and "not available" in r.json()["detail"]


def test_failed_order_takes_no_stock(customer, anon):
    """Line 1 is fine, line 2 fails: the whole transaction must roll back."""
    before = anon.get("/products/1").json()["PRD_Stock"]
    r = customer.post("/orders", json={"items": [
        {"ORI_PRD_Id": 1, "ORI_Quantity": 1},
        {"ORI_PRD_Id": 6, "ORI_Quantity": 1},
    ]})
    assert r.status_code == 400
    assert anon.get("/products/1").json()["PRD_Stock"] == before


def test_order_validation(customer):
    assert customer.post("/orders", json={"items": []}).status_code == 422
    assert customer.post("/orders", json={"items": [{"ORI_PRD_Id": 1, "ORI_Quantity": 0}]}).status_code == 422


# ----------------------------------------------------------------- admin
def test_admin_status_transitions(admin):
    # Seed order 4 is Pending.
    assert admin.put("/admin/orders/4/status", json={"ORD_Status": "Delivered"}).status_code == 400
    assert admin.put("/admin/orders/4/status", json={"ORD_Status": "Paid"}).json()["ORD_Status"] == "Paid"
    assert admin.put("/admin/orders/4/status", json={"ORD_Status": "Shipped"}).json()["ORD_Status"] == "Shipped"
    pending = admin.get("/admin/orders", params={"status": "Pending"}).json()
    assert all(o["ORD_Status"] == "Pending" for o in pending)


def test_admin_product_crud(admin, anon):
    sku = f"TST-{uuid.uuid4().hex[:6].upper()}"
    body = {"PRD_CAT_Id": 1, "PRD_Sku": sku, "PRD_Name": "Test Gadget", "PRD_Desc": "from tests",
            "PRD_Price": 9.99, "PRD_Stock": 5, "PRD_ImageUrl": None, "PRD_IsActive": True}

    created = admin.post("/products", json=body)
    assert created.status_code == 201, created.text
    prd_id = created.json()["PRD_Id"]
    assert created.json()["CAT_Name"] == "Electronics"

    assert admin.post("/products", json=body).status_code == 409  # duplicate SKU
    assert admin.post("/products", json={**body, "PRD_Sku": sku + "X", "PRD_CAT_Id": 999}).status_code == 400

    updated = admin.put(f"/products/{prd_id}", json={**body, "PRD_Price": 12.5}).json()
    assert updated["PRD_Price"] == 12.5

    assert admin.delete(f"/products/{prd_id}").status_code == 204
    assert anon.get(f"/products/{prd_id}").status_code == 404
    # Products that are on orders cannot be deleted.
    assert admin.delete("/products/1").status_code == 400


def test_admin_category_rules(admin):
    assert admin.post("/categories", json={"CAT_Name": "books"}).status_code == 409
    assert admin.delete("/categories/1").status_code == 400  # has products
    garden = admin.post("/categories", json={"CAT_Name": "Garden", "CAT_Desc": "Outdoor"}).json()
    assert admin.delete(f"/categories/{garden['CAT_Id']}").status_code == 204


def test_admin_lists_customers(admin):
    emails = {c["CUS_Email"] for c in admin.get("/customers").json()}
    assert {"admin@shop.local", "customer1@shop.local", "erin@example.com"} <= emails
