"""HTTP tests for the REST API (testing stack, real Keycloak tokens).

Expected numbers come from db/init/sql/seed.sql: 24 products, 1 inactive
(HOM-0005, id 16), 1 out of stock (ELE-0006, id 6).
"""
import uuid

import pytest

pytestmark = pytest.mark.api


# ---------------------------------------------------------------- public
def test_health_reports_testing_database(api):
    body = api.get("/health").json()
    assert body == {"status": "ok", "env": "testing", "database": "shop_test_db"}


def test_categories(api):
    names = [c["Name"] for c in api.get("/categories").json()]
    assert names == ["Books", "Electronics", "Home", "Sports", "Toys"]


def test_product_list_hides_inactive_and_pages(api):
    body = api.get("/products", params={"pageSize": 5, "page": 2}).json()
    assert body["total"] == 23
    assert body["page"] == 2 and body["pageSize"] == 5 and len(body["items"]) == 5
    assert all(p["IsActive"] for p in body["items"])


def test_product_filter_search_and_sort(api):
    books = api.get("/products", params={"categoryId": 2}).json()
    assert books["total"] == 5

    found = api.get("/products", params={"search": "keyboard"}).json()
    assert [p["Sku"] for p in found["items"]] == ["ELE-0003"]

    prices = [p["Price"] for p in api.get("/products", params={"sort": "price_asc", "pageSize": 100}).json()["items"]]
    assert prices == sorted(prices)


def test_inactive_product_only_visible_to_admin(api, admin):
    assert api.get("/products/16").status_code == 404
    assert admin.get("/products/16").json()["Sku"] == "HOM-0005"
    assert admin.get("/products", params={"includeInactive": True}).json()["total"] == 24
    assert api.get("/products", params={"includeInactive": True}).json()["total"] == 23


# ------------------------------------------------------------------ auth
def test_protected_endpoints_need_a_valid_token(api, api_client):
    assert api.get("/orders").status_code == 401
    bad = api_client("not-a-jwt")
    assert bad.get("/orders").status_code == 401


def test_customer_cannot_use_admin_endpoints(customer):
    assert customer.get("/customers").status_code == 403
    assert customer.post("/categories", json={"Name": "Nope"}).status_code == 403


def test_me_links_seeded_customer(customer):
    me = customer.get("/me").json()
    assert me["Id"] == 2 and me["Email"] == "customer1@shop.local"
    assert me["KeycloakId"]
    assert "shop-customer" in customer.get("/me/token").json()["roles"]


# ---------------------------------------------------------------- orders
def test_my_orders_only_contains_mine(customer, customer2):
    numbers = {o["Number"] for o in customer.get("/orders").json()}
    assert {"ORD-SEED-0001", "ORD-SEED-0002"} <= numbers
    assert "ORD-SEED-0003" not in numbers
    # Order 3 belongs to customer2: customer1 gets 404, not 403.
    assert customer.get("/orders/3").status_code == 404
    assert customer2.get("/orders/3").json()["Number"] == "ORD-SEED-0003"


def test_order_lifecycle_updates_stock(customer, api):
    stock_before = api.get("/products/2").json()["Stock"]

    r = customer.post("/orders", json={"items": [{"ProductId": 2, "Quantity": 3}]})
    assert r.status_code == 201, r.text
    order = r.json()
    assert order["Status"] == "Pending"
    assert order["Total"] == pytest.approx(3 * 39.50)
    assert order["ShipAddress"] == "22 Market Road, Leeds, LS1 4AB"
    assert api.get("/products/2").json()["Stock"] == stock_before - 3

    paid = customer.post(f"/orders/{order['Id']}/pay").json()
    assert paid["Status"] == "Paid"

    cancelled = customer.post(f"/orders/{order['Id']}/cancel").json()
    assert cancelled["Status"] == "Cancelled"
    assert api.get("/products/2").json()["Stock"] == stock_before


def test_out_of_stock_and_inactive_are_rejected(customer):
    r = customer.post("/orders", json={"items": [{"ProductId": 6, "Quantity": 1}]})
    assert r.status_code == 400 and "Not enough stock" in r.json()["detail"]
    r = customer.post("/orders", json={"items": [{"ProductId": 16, "Quantity": 1}]})
    assert r.status_code == 400 and "not available" in r.json()["detail"]


def test_failed_order_takes_no_stock(customer, api):
    """Line 1 is fine, line 2 fails: the whole transaction must roll back."""
    before = api.get("/products/1").json()["Stock"]
    r = customer.post("/orders", json={"items": [
        {"ProductId": 1, "Quantity": 1},
        {"ProductId": 6, "Quantity": 1},
    ]})
    assert r.status_code == 400
    assert api.get("/products/1").json()["Stock"] == before


def test_order_validation(customer):
    assert customer.post("/orders", json={"items": []}).status_code == 422
    assert customer.post("/orders", json={"items": [{"ProductId": 1, "Quantity": 0}]}).status_code == 422


# ----------------------------------------------------------------- admin
def test_admin_status_transitions(admin):
    # Seed order 4 is Pending.
    assert admin.put("/admin/orders/4/status", json={"Status": "Delivered"}).status_code == 400
    assert admin.put("/admin/orders/4/status", json={"Status": "Paid"}).json()["Status"] == "Paid"
    assert admin.put("/admin/orders/4/status", json={"Status": "Shipped"}).json()["Status"] == "Shipped"
    pending = admin.get("/admin/orders", params={"status": "Pending"}).json()
    assert all(o["Status"] == "Pending" for o in pending)


def test_admin_product_crud(admin, api):
    sku = f"TST-{uuid.uuid4().hex[:6].upper()}"
    body = {"CategoryId": 1, "Sku": sku, "Name": "Test Gadget", "Description": "from tests",
            "Price": 9.99, "Stock": 5, "ImageUrl": None, "IsActive": True}

    created = admin.post("/products", json=body)
    assert created.status_code == 201, created.text
    prd_id = created.json()["Id"]
    assert created.json()["CategoryName"] == "Electronics"

    assert admin.post("/products", json=body).status_code == 409  # duplicate SKU
    assert admin.post("/products", json={**body, "Sku": sku + "X", "CategoryId": 999}).status_code == 400

    updated = admin.put(f"/products/{prd_id}", json={**body, "Price": 12.5}).json()
    assert updated["Price"] == 12.5

    assert admin.delete(f"/products/{prd_id}").status_code == 204
    assert api.get(f"/products/{prd_id}").status_code == 404
    # Products that are on orders cannot be deleted.
    assert admin.delete("/products/1").status_code == 400


def test_admin_category_rules(admin):
    assert admin.post("/categories", json={"Name": "books"}).status_code == 409
    assert admin.delete("/categories/1").status_code == 400  # has products
    garden = admin.post("/categories", json={"Name": "Garden", "Description": "Outdoor"}).json()
    assert admin.delete(f"/categories/{garden['Id']}").status_code == 204


def test_admin_lists_customers(admin):
    emails = {c["Email"] for c in admin.get("/customers").json()}
    assert {"admin@shop.local", "customer1@shop.local", "erin@example.com"} <= emails
