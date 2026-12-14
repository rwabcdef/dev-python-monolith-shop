"""Explicit mapping between database columns and service models.

This is the only place where database column names (``PRD_Id``) and model
field names (``Product.Id``) meet.  Every field is mapped by hand, one line
each, so you can see exactly which column feeds which field.

* ``from_row``  - a result row (column name -> value) to a model.
* ``to_params`` - an input model to SQL parameters.  The keys are the column
  names, and the repositories use them as ``:PRD_Name``-style parameters.

When a column or field is added, renamed or removed, change the SQL in the
repository and the matching line here.
"""
from collections.abc import Mapping
from typing import Any

from app.models import (
    Category,
    CategoryIn,
    Customer,
    CustomerUpdate,
    Order,
    OrderItem,
    Product,
    ProductIn,
)

Row = Mapping[str, Any]


class CategoryMapper:
    @staticmethod
    def from_row(row: Row) -> Category:
        return Category(
            Id=row["CAT_Id"],
            Name=row["CAT_Name"],
            Description=row["CAT_Desc"],
            CreatedAt=row["CAT_CreatedAt"],
        )

    @staticmethod
    def to_params(data: CategoryIn) -> dict[str, Any]:
        return {
            "CAT_Name": data.Name,
            "CAT_Desc": data.Description,
        }


class ProductMapper:
    @staticmethod
    def from_row(row: Row) -> Product:
        return Product(
            Id=row["PRD_Id"],
            CategoryId=row["PRD_CAT_Id"],
            Sku=row["PRD_Sku"],
            Name=row["PRD_Name"],
            Description=row["PRD_Desc"],
            Price=row["PRD_Price"],
            Stock=row["PRD_Stock"],
            ImageUrl=row["PRD_ImageUrl"],
            IsActive=row["PRD_IsActive"],
            CreatedAt=row["PRD_CreatedAt"],
            UpdatedAt=row["PRD_UpdatedAt"],
            CategoryName=row["CAT_Name"],  # joined from Category
        )

    @staticmethod
    def to_params(data: ProductIn) -> dict[str, Any]:
        return {
            "PRD_CAT_Id": data.CategoryId,
            "PRD_Sku": data.Sku,
            "PRD_Name": data.Name,
            "PRD_Desc": data.Description,
            "PRD_Price": data.Price,
            "PRD_Stock": data.Stock,
            "PRD_ImageUrl": data.ImageUrl,
            "PRD_IsActive": data.IsActive,
        }


class CustomerMapper:
    @staticmethod
    def from_row(row: Row) -> Customer:
        return Customer(
            Id=row["CUS_Id"],
            KeycloakId=row["CUS_KeycloakId"],
            Email=row["CUS_Email"],
            FirstName=row["CUS_FirstName"],
            LastName=row["CUS_LastName"],
            Phone=row["CUS_Phone"],
            Address=row["CUS_Address"],
            CreatedAt=row["CUS_CreatedAt"],
        )

    @staticmethod
    def to_params(data: CustomerUpdate) -> dict[str, Any]:
        return {
            "CUS_FirstName": data.FirstName,
            "CUS_LastName": data.LastName,
            "CUS_Phone": data.Phone,
            "CUS_Address": data.Address,
        }


class OrderMapper:
    @staticmethod
    def from_row(row: Row) -> Order:
        return Order(
            Id=row["ORD_Id"],
            CustomerId=row["ORD_CUS_Id"],
            Number=row["ORD_Number"],
            Status=row["ORD_Status"],
            Total=row["ORD_Total"],
            ShipAddress=row["ORD_ShipAddress"],
            CreatedAt=row["ORD_CreatedAt"],
            CustomerEmail=row["CUS_Email"],  # joined from Customer
        )


class OrderItemMapper:
    @staticmethod
    def from_row(row: Row) -> OrderItem:
        return OrderItem(
            Id=row["ORI_Id"],
            OrderId=row["ORI_ORD_Id"],
            ProductId=row["ORI_PRD_Id"],
            Quantity=row["ORI_Quantity"],
            UnitPrice=row["ORI_UnitPrice"],
            LineTotal=row["ORI_LineTotal"],
            ProductName=row["PRD_Name"],  # joined from Product
            ProductSku=row["PRD_Sku"],
        )
