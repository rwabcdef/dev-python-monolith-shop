"""Data shapes shared by the service and API layers.

Field names are independent of the database (``Product.Id``, not ``PRD_Id``).
The data layer converts rows to and from these models in app/data/mappers.py,
where every field is mapped explicitly.  The API returns these models, so the
JSON uses the same names.
"""
from datetime import datetime
from decimal import Decimal
from typing import Annotated, Generic, Literal, TypeVar

from pydantic import BaseModel, Field, PlainSerializer

# Numeric columns come back as Decimal; send them as JSON numbers, not strings.
Money = Annotated[
    Decimal, PlainSerializer(float, return_type=float, when_used="json")
]

OrderStatus = Literal["Pending", "Paid", "Shipped", "Delivered", "Cancelled"]
ProductSort = Literal["name", "price_asc", "price_desc", "newest"]

T = TypeVar("T")


class PagedResult(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    pageSize: int


# --------------------------------------------------------------- Category
class CategoryIn(BaseModel):
    Name: str = Field(min_length=1, max_length=100)
    Description: str | None = Field(default=None, max_length=500)


class Category(BaseModel):
    Id: int
    Name: str
    Description: str | None = None
    CreatedAt: datetime | None = None


# ---------------------------------------------------------------- Product
class ProductIn(BaseModel):
    CategoryId: int
    Sku: str = Field(min_length=1, max_length=30)
    Name: str = Field(min_length=1, max_length=200)
    Description: str | None = None
    Price: Money = Field(ge=0, max_digits=10, decimal_places=2)
    Stock: int = Field(default=0, ge=0)
    ImageUrl: str | None = Field(default=None, max_length=500)
    IsActive: bool = True


class Product(BaseModel):
    Id: int
    CategoryId: int
    Sku: str
    Name: str
    Description: str | None = None
    Price: Money
    Stock: int
    ImageUrl: str | None = None
    IsActive: bool
    CreatedAt: datetime | None = None
    UpdatedAt: datetime | None = None
    CategoryName: str | None = None  # joined from Category


# --------------------------------------------------------------- Customer
class CustomerUpdate(BaseModel):
    FirstName: str = Field(min_length=1, max_length=100)
    LastName: str = Field(min_length=1, max_length=100)
    Phone: str | None = Field(default=None, max_length=30)
    Address: str | None = Field(default=None, max_length=500)


class Customer(BaseModel):
    Id: int
    KeycloakId: str | None = None
    Email: str
    FirstName: str
    LastName: str
    Phone: str | None = None
    Address: str | None = None
    CreatedAt: datetime | None = None


# ------------------------------------------------------------------ Order
class OrderLineIn(BaseModel):
    ProductId: int
    Quantity: int = Field(ge=1, le=100)


class OrderCreate(BaseModel):
    items: list[OrderLineIn] = Field(min_length=1)
    # Falls back to the customer's saved address when omitted.
    ShipAddress: str | None = Field(default=None, max_length=500)


class OrderStatusUpdate(BaseModel):
    Status: OrderStatus


class OrderItem(BaseModel):
    Id: int
    OrderId: int
    ProductId: int
    Quantity: int
    UnitPrice: Money
    LineTotal: Money
    ProductName: str | None = None  # joined from Product
    ProductSku: str | None = None


class Order(BaseModel):
    Id: int
    CustomerId: int
    Number: str
    Status: OrderStatus
    Total: Money
    ShipAddress: str
    CreatedAt: datetime | None = None
    CustomerEmail: str | None = None  # joined from Customer
    items: list[OrderItem] = []


# ------------------------------------------------------------------- Auth
class CurrentUser(BaseModel):
    """The caller, as described by a validated Keycloak access token."""

    sub: str
    username: str
    email: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    roles: list[str] = []
    is_admin: bool = False
