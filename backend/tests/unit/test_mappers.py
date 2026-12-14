"""The row <-> model mappers in app/data/mappers.py, without a database."""
from datetime import UTC, datetime
from decimal import Decimal

from app.data.mappers import (
    CategoryMapper, CustomerMapper, OrderItemMapper, OrderMapper, ProductMapper,
)
from app.models import CategoryIn, CustomerUpdate, ProductIn

NOW = datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)


def test_category_row_and_params():
    row = {"CAT_Id": 1, "CAT_Name": "Books", "CAT_Desc": "Paper", "CAT_CreatedAt": NOW}
    cat = CategoryMapper.from_row(row)
    assert (cat.Id, cat.Name, cat.Description, cat.CreatedAt) == (1, "Books", "Paper", NOW)
    assert CategoryMapper.to_params(CategoryIn(Name="Toys", Description=None)) == {
        "CAT_Name": "Toys", "CAT_Desc": None,
    }


def test_product_row_and_params():
    row = {
        "PRD_Id": 7, "PRD_CAT_Id": 2, "PRD_Sku": "MUG-1", "PRD_Name": "Mug", "PRD_Desc": "Big",
        "PRD_Price": Decimal("9.50"), "PRD_Stock": 4, "PRD_ImageUrl": "/m.png", "PRD_IsActive": True,
        "PRD_CreatedAt": NOW, "PRD_UpdatedAt": None, "CAT_Name": "Kitchen",
    }
    p = ProductMapper.from_row(row)
    assert p.model_dump() == {
        "Id": 7, "CategoryId": 2, "Sku": "MUG-1", "Name": "Mug", "Description": "Big",
        "Price": Decimal("9.50"), "Stock": 4, "ImageUrl": "/m.png", "IsActive": True,
        "CreatedAt": NOW, "UpdatedAt": None, "CategoryName": "Kitchen",
    }
    data = ProductIn(CategoryId=2, Sku="MUG-1", Name="Mug", Description="Big",
                     Price=Decimal("9.50"), Stock=4, ImageUrl="/m.png", IsActive=False)
    assert ProductMapper.to_params(data) == {
        "PRD_CAT_Id": 2, "PRD_Sku": "MUG-1", "PRD_Name": "Mug", "PRD_Desc": "Big",
        "PRD_Price": Decimal("9.50"), "PRD_Stock": 4, "PRD_ImageUrl": "/m.png", "PRD_IsActive": False,
    }


def test_customer_row_and_params():
    row = {
        "CUS_Id": 3, "CUS_KeycloakId": "kc-3", "CUS_Email": "a@b.c", "CUS_FirstName": "Ann",
        "CUS_LastName": "Lee", "CUS_Phone": "123", "CUS_Address": "1 Road", "CUS_CreatedAt": NOW,
    }
    c = CustomerMapper.from_row(row)
    assert c.model_dump() == {
        "Id": 3, "KeycloakId": "kc-3", "Email": "a@b.c", "FirstName": "Ann",
        "LastName": "Lee", "Phone": "123", "Address": "1 Road", "CreatedAt": NOW,
    }
    data = CustomerUpdate(FirstName="Ann", LastName="Lee", Phone=None, Address="2 Road")
    assert CustomerMapper.to_params(data) == {
        "CUS_FirstName": "Ann", "CUS_LastName": "Lee", "CUS_Phone": None, "CUS_Address": "2 Road",
    }


def test_order_and_item_rows():
    order = OrderMapper.from_row({
        "ORD_Id": 5, "ORD_CUS_Id": 3, "ORD_Number": "ORD-1", "ORD_Status": "Paid",
        "ORD_Total": Decimal("19.00"), "ORD_ShipAddress": "1 Road", "ORD_CreatedAt": NOW,
        "CUS_Email": "a@b.c",
    })
    assert order.model_dump() == {
        "Id": 5, "CustomerId": 3, "Number": "ORD-1", "Status": "Paid", "Total": Decimal("19.00"),
        "ShipAddress": "1 Road", "CreatedAt": NOW, "CustomerEmail": "a@b.c", "items": [],
    }
    item = OrderItemMapper.from_row({
        "ORI_Id": 9, "ORI_ORD_Id": 5, "ORI_PRD_Id": 7, "ORI_Quantity": 2,
        "ORI_UnitPrice": Decimal("9.50"), "ORI_LineTotal": Decimal("19.00"),
        "PRD_Name": "Mug", "PRD_Sku": "MUG-1",
    })
    assert item.model_dump() == {
        "Id": 9, "OrderId": 5, "ProductId": 7, "Quantity": 2, "UnitPrice": Decimal("9.50"),
        "LineTotal": Decimal("19.00"), "ProductName": "Mug", "ProductSku": "MUG-1",
    }
