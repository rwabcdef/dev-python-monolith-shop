"""Data shapes shared by all layers.

Field names match the database columns exactly (``PRD_Id``, ``PRD_Name`` ...),
so a row maps straight onto a model and the JSON the API returns uses the
same names as the tables.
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
    CAT_Name: str = Field(min_length=1, max_length=100)
    CAT_Desc: str | None = Field(default=None, max_length=500)


class Category(BaseModel):
    CAT_Id: int
    CAT_Name: str
    CAT_Desc: str | None = None
    CAT_CreatedAt: datetime | None = None


# ---------------------------------------------------------------- Product
class ProductIn(BaseModel):
    PRD_CAT_Id: int
    PRD_Sku: str = Field(min_length=1, max_length=30)
    PRD_Name: str = Field(min_length=1, max_length=200)
    PRD_Desc: str | None = None
    PRD_Price: Money = Field(ge=0, max_digits=10, decimal_places=2)
    PRD_Stock: int = Field(default=0, ge=0)
    PRD_ImageUrl: str | None = Field(default=None, max_length=500)
    PRD_IsActive: bool = True


class Product(BaseModel):
    PRD_Id: int
    PRD_CAT_Id: int
    PRD_Sku: str
    PRD_Name: str
    PRD_Desc: str | None = None
    PRD_Price: Money
    PRD_Stock: int
    PRD_ImageUrl: str | None = None
    PRD_IsActive: bool
    PRD_CreatedAt: datetime | None = None
    PRD_UpdatedAt: datetime | None = None
    CAT_Name: str | None = None  # joined from Category


# --------------------------------------------------------------- Customer
class CustomerUpdate(BaseModel):
    CUS_FirstName: str = Field(min_length=1, max_length=100)
    CUS_LastName: str = Field(min_length=1, max_length=100)
    CUS_Phone: str | None = Field(default=None, max_length=30)
    CUS_Address: str | None = Field(default=None, max_length=500)


class Customer(BaseModel):
    CUS_Id: int
    CUS_KeycloakId: str | None = None
    CUS_Email: str
    CUS_FirstName: str
    CUS_LastName: str
    CUS_Phone: str | None = None
    CUS_Address: str | None = None
    CUS_CreatedAt: datetime | None = None


# ------------------------------------------------------------------ Order
class OrderLineIn(BaseModel):
    ORI_PRD_Id: int
    ORI_Quantity: int = Field(ge=1, le=100)


class OrderCreate(BaseModel):
    items: list[OrderLineIn] = Field(min_length=1)
    # Falls back to the customer's saved address when omitted.
    ORD_ShipAddress: str | None = Field(default=None, max_length=500)


class OrderStatusUpdate(BaseModel):
    ORD_Status: OrderStatus


class OrderItem(BaseModel):
    ORI_Id: int
    ORI_ORD_Id: int
    ORI_PRD_Id: int
    ORI_Quantity: int
    ORI_UnitPrice: Money
    ORI_LineTotal: Money
    PRD_Name: str | None = None  # joined from Product
    PRD_Sku: str | None = None


class Order(BaseModel):
    ORD_Id: int
    ORD_CUS_Id: int
    ORD_Number: str
    ORD_Status: OrderStatus
    ORD_Total: Money
    ORD_ShipAddress: str
    ORD_CreatedAt: datetime | None = None
    CUS_Email: str | None = None  # joined from Customer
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
