import pytest
from unittest.mock import create_autospec

from app.data.category_repository import CategoryRepository
from app.data.product_repository import ProductRepository
from app.services.errors import BusinessRuleError, ConflictError, NotFoundError
from app.services.product_service import ProductService
from app.models import Category, Product, ProductIn
from datetime import datetime
from decimal import Decimal

# from: C:\Users\rwabc\Software\Development\python-monolith-shop\tests
#
# run all tests
# ..\backend\.venv\Scripts\python -m pytest ..\backend\tests\unit\test_product_service.py -v
#
# run a specified test
# ..\backend\.venv\Scripts\python -m pytest ..\backend\tests\unit\test_product_service.py::test_product_not_found -v


# Get a product that does exist
def test_product_found():
    # Arrange
    prd_id = 3
    product = Product(
    Id=prd_id, CategoryId=4, Sku="ele-001", Name="TV 26 inch",
    Description="TV 26 inch", Price=Decimal("235.50"), Stock=17,
    IsActive=True, CreatedAt=datetime(2024, 7, 12),
)

    productRepo = create_autospec(ProductRepository, instance=True)
    categoryRepo = create_autospec(CategoryRepository, instance=True)
    productRepo.get.return_value = product
    productSvc = ProductService(productRepo, categoryRepo)

    # Act
    ret = productSvc.get(prd_id)

    # Assert
    assert ret.Id == prd_id

    productRepo.get.assert_called_once_with(prd_id)


# Get a product that doesn't exist
def test_product_not_found():
    prd_id = 3
    productRepo = create_autospec(ProductRepository, instance=True)
    categoryRepo = create_autospec(CategoryRepository, instance=True)
    productRepo.get.return_value = None
    productSvc = ProductService(productRepo, categoryRepo)

    # checks that a NotFoundError is raised
    with pytest.raises(NotFoundError): #
        productSvc.get(prd_id)

    productRepo.get.assert_called_once_with(prd_id)


# ---------------------------------------------------------------------------
# Shared set-up for the tests below
# ---------------------------------------------------------------------------
@pytest.fixture
def productRepo():
    return create_autospec(ProductRepository, instance=True)


@pytest.fixture
def categoryRepo():
    repo = create_autospec(CategoryRepository, instance=True)
    repo.get.return_value = Category(Id=4, Name="Electronics")  # category 4 exists
    return repo


@pytest.fixture
def productSvc(productRepo, categoryRepo):
    return ProductService(productRepo, categoryRepo)


def make_product(**overrides) -> Product:
    data = dict(
        Id=3, CategoryId=4, Sku="ele-001", Name="TV 26 inch", Description="TV 26 inch",
        Price=Decimal("235.50"), Stock=17, IsActive=True, CreatedAt=datetime(2024, 7, 12),
    )
    data.update(overrides)
    return Product(**data)


def make_product_in(**overrides) -> ProductIn:
    data = dict(
        CategoryId=4, Sku="ele-002", Name="TV 32 inch", Description="TV 32 inch",
        Price=Decimal("299.00"), Stock=5, IsActive=True,
    )
    data.update(overrides)
    return ProductIn(**data)


# ---------------------------------------------------------------------------
# get
# ---------------------------------------------------------------------------
def test_inactive_product_is_hidden_from_customers(productSvc, productRepo):
    productRepo.get.return_value = make_product(IsActive=False)

    with pytest.raises(NotFoundError):
        productSvc.get(3)


def test_inactive_product_is_visible_with_include_inactive(productSvc, productRepo):
    productRepo.get.return_value = make_product(IsActive=False)

    ret = productSvc.get(3, include_inactive=True)

    assert ret.Id == 3 and ret.IsActive is False


# ---------------------------------------------------------------------------
# search
# ---------------------------------------------------------------------------
def test_search_returns_paged_result(productSvc, productRepo):
    items = [make_product(Id=1), make_product(Id=2)]
    productRepo.search.return_value = (items, 14)

    page = productSvc.search(page=2, page_size=5)

    assert page.items == items
    assert (page.total, page.page, page.pageSize) == (14, 2, 5)


def test_search_turns_page_into_limit_and_offset(productSvc, productRepo):
    productRepo.search.return_value = ([], 0)

    productSvc.search(page=3, page_size=10)

    kwargs = productRepo.search.call_args.kwargs
    assert (kwargs["limit"], kwargs["offset"]) == (10, 20)


def test_search_page_below_one_becomes_page_one(productSvc, productRepo):
    productRepo.search.return_value = ([], 0)

    page = productSvc.search(page=0)

    assert page.page == 1
    assert productRepo.search.call_args.kwargs["offset"] == 0


def test_search_page_size_is_capped_at_100(productSvc, productRepo):
    productRepo.search.return_value = ([], 0)

    page = productSvc.search(page_size=10_000)

    assert page.pageSize == 100
    assert productRepo.search.call_args.kwargs["limit"] == 100


def test_search_page_size_below_one_becomes_one(productSvc, productRepo):
    productRepo.search.return_value = ([], 0)

    page = productSvc.search(page_size=0)

    assert page.pageSize == 1


def test_search_text_is_trimmed(productSvc, productRepo):
    productRepo.search.return_value = ([], 0)

    productSvc.search(search="  tv  ")

    assert productRepo.search.call_args.kwargs["text"] == "tv"


def test_search_blank_text_means_no_filter(productSvc, productRepo):
    productRepo.search.return_value = ([], 0)

    productSvc.search(search="   ")

    assert productRepo.search.call_args.kwargs["text"] is None


def test_search_passes_filters_through(productSvc, productRepo):
    productRepo.search.return_value = ([], 0)

    productSvc.search(category_id=4, sort="price_desc", include_inactive=True)

    productRepo.search.assert_called_once_with(
        category_id=4, text=None, include_inactive=True, sort="price_desc", limit=12, offset=0,
    )


# ---------------------------------------------------------------------------
# create
# ---------------------------------------------------------------------------
def test_create_saves_valid_product(productSvc, productRepo):
    data = make_product_in()
    productRepo.get_by_sku.return_value = None
    productRepo.create.return_value = make_product(Id=25, Sku="ele-002")

    ret = productSvc.create(data)

    assert ret.Id == 25
    productRepo.create.assert_called_once_with(data)


def test_create_rejects_unknown_category(productSvc, productRepo, categoryRepo):
    categoryRepo.get.return_value = None

    with pytest.raises(BusinessRuleError, match="Category 99 does not exist"):
        productSvc.create(make_product_in(CategoryId=99))

    productRepo.create.assert_not_called()


def test_create_rejects_duplicate_sku(productSvc, productRepo):
    productRepo.get_by_sku.return_value = make_product(Id=7, Sku="ele-002")

    with pytest.raises(ConflictError, match="SKU 'ele-002'"):
        productSvc.create(make_product_in(Sku="ele-002"))

    productRepo.create.assert_not_called()


# ---------------------------------------------------------------------------
# update
# ---------------------------------------------------------------------------
def test_update_saves_changes(productSvc, productRepo):
    data = make_product_in(Price=Decimal("199.00"))
    productRepo.get.return_value = make_product()
    productRepo.get_by_sku.return_value = None
    productRepo.update.return_value = make_product(Price=Decimal("199.00"))

    ret = productSvc.update(3, data)

    assert ret.Price == Decimal("199.00")
    productRepo.update.assert_called_once_with(3, data)


def test_update_missing_product_is_not_found(productSvc, productRepo):
    productRepo.get.return_value = None

    with pytest.raises(NotFoundError):
        productSvc.update(3, make_product_in())

    productRepo.update.assert_not_called()


def test_update_may_keep_its_own_sku(productSvc, productRepo):
    productRepo.get.return_value = make_product()
    productRepo.get_by_sku.return_value = make_product()  # the same product (Id 3)

    productSvc.update(3, make_product_in(Sku="ele-001"))

    productRepo.update.assert_called_once()


def test_update_rejects_sku_of_another_product(productSvc, productRepo):
    productRepo.get.return_value = make_product()
    productRepo.get_by_sku.return_value = make_product(Id=8, Sku="ele-008")

    with pytest.raises(ConflictError):
        productSvc.update(3, make_product_in(Sku="ele-008"))

    productRepo.update.assert_not_called()


# ---------------------------------------------------------------------------
# delete
# ---------------------------------------------------------------------------
def test_delete_removes_unordered_product(productSvc, productRepo):
    productRepo.get.return_value = make_product()
    productRepo.has_order_items.return_value = False

    productSvc.delete(3)

    productRepo.delete.assert_called_once_with(3)


def test_delete_refuses_ordered_product(productSvc, productRepo):
    productRepo.get.return_value = make_product()
    productRepo.has_order_items.return_value = True

    with pytest.raises(BusinessRuleError, match="IsActive=false"):
        productSvc.delete(3)

    productRepo.delete.assert_not_called()


def test_delete_missing_product_is_not_found(productSvc, productRepo):
    productRepo.get.return_value = None

    with pytest.raises(NotFoundError):
        productSvc.delete(3)

    productRepo.delete.assert_not_called()