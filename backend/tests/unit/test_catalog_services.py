from decimal import Decimal

import pytest

from app.models import CategoryIn, CurrentUser, ProductIn
from app.services.category_service import CategoryService
from app.services.customer_service import CustomerService
from app.services.errors import BusinessRuleError, ConflictError, NotFoundError
from app.services.product_service import ProductService
from tests.unit.fakes import FakeCategoryRepository, FakeCustomerRepository, FakeProductRepository


@pytest.fixture
def catalog():
    products = FakeProductRepository()
    categories = FakeCategoryRepository(products)
    categories.add("Books")
    return ProductService(products, categories), CategoryService(categories), products


def product_in(**overrides):
    data = dict(PRD_CAT_Id=1, PRD_Sku="NEW-1", PRD_Name="New", PRD_Price=Decimal("3.00"), PRD_Stock=1)
    data.update(overrides)
    return ProductIn(**data)


def test_search_pages_and_hides_inactive(catalog):
    svc, _, products = catalog
    for i in range(5):
        products.add(f"Item {i}", 1, 1)
    products.add("Hidden", 1, 1, active=False)

    page = svc.search(page=2, page_size=2)
    assert page.total == 5 and [p.PRD_Name for p in page.items] == ["Item 2", "Item 3"]
    assert svc.search(include_inactive=True).total == 6


def test_page_size_is_clamped(catalog):
    svc, _, _ = catalog
    assert svc.search(page_size=10_000).pageSize == 100


def test_inactive_product_is_hidden_from_customers(catalog):
    svc, _, products = catalog
    hidden = products.add("Hidden", 1, 1, active=False)
    with pytest.raises(NotFoundError):
        svc.get(hidden.PRD_Id)
    assert svc.get(hidden.PRD_Id, include_inactive=True).PRD_Name == "Hidden"


def test_create_product_checks_category_and_sku(catalog):
    svc, _, products = catalog
    products.add("Existing", 1, 1, sku="DUP-1")
    with pytest.raises(BusinessRuleError, match="Category 99"):
        svc.create(product_in(PRD_CAT_Id=99))
    with pytest.raises(ConflictError, match="SKU"):
        svc.create(product_in(PRD_Sku="dup-1"))
    assert svc.create(product_in()).PRD_Sku == "NEW-1"


def test_ordered_product_cannot_be_deleted(catalog):
    svc, _, products = catalog
    p = products.add("Sold", 1, 1)
    products.ordered.add(p.PRD_Id)
    with pytest.raises(BusinessRuleError, match="PRD_IsActive"):
        svc.delete(p.PRD_Id)


def test_category_rules(catalog):
    _, cats, products = catalog
    with pytest.raises(ConflictError):
        cats.create(CategoryIn(CAT_Name="books"))
    products.add("A book", 1, 1, cat_id=1)
    with pytest.raises(BusinessRuleError, match="still has products"):
        cats.delete(1)
    toys = cats.create(CategoryIn(CAT_Name="Toys"))
    cats.delete(toys.CAT_Id)
    with pytest.raises(NotFoundError):
        cats.get(toys.CAT_Id)


def test_customer_is_linked_by_email_then_by_keycloak_id():
    repo = FakeCustomerRepository()
    seeded = repo.add("chris@shop.local", "Chris", "Customer")
    svc = CustomerService(repo)
    user = CurrentUser(sub="kc-1", username="chris", email="Chris@Shop.local")

    linked = svc.get_or_create_for_user(user)
    assert linked.CUS_Id == seeded.CUS_Id and linked.CUS_KeycloakId == "kc-1"
    assert svc.get_or_create_for_user(user).CUS_Id == seeded.CUS_Id

    other = CurrentUser(sub="kc-2", username="imposter", email="chris@shop.local")
    with pytest.raises(ConflictError):
        svc.get_or_create_for_user(other)


def test_unknown_user_becomes_new_customer():
    svc = CustomerService(FakeCustomerRepository())
    user = CurrentUser(sub="kc-9", username="zed", email="zed@x.com", first_name="Zed")
    c = svc.get_or_create_for_user(user)
    assert (c.CUS_Email, c.CUS_FirstName, c.CUS_KeycloakId) == ("zed@x.com", "Zed", "kc-9")
