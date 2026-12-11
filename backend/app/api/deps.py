"""Wires the layers together per request: Db -> repositories -> services."""
from fastapi import Depends

from app.data.category_repository import CategoryRepository
from app.data.customer_repository import CustomerRepository
from app.data.db import Db, get_db
from app.data.order_repository import OrderRepository
from app.data.product_repository import ProductRepository
from app.services.category_service import CategoryService
from app.services.customer_service import CustomerService
from app.services.order_service import OrderService
from app.services.product_service import ProductService


def category_service(db: Db = Depends(get_db)) -> CategoryService:
    return CategoryService(CategoryRepository(db))


def product_service(db: Db = Depends(get_db)) -> ProductService:
    return ProductService(ProductRepository(db), CategoryRepository(db))


def customer_service(db: Db = Depends(get_db)) -> CustomerService:
    return CustomerService(CustomerRepository(db))


def order_service(db: Db = Depends(get_db)) -> OrderService:
    return OrderService(
        OrderRepository(db),
        ProductRepository(db),
        CustomerService(CustomerRepository(db)),
    )
