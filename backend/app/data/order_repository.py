from decimal import Decimal

from app.data.db import Db
from app.data.mappers import OrderItemMapper, OrderMapper
from app.models import Order, OrderItem, OrderStatus

_SELECT_ORDER = """
SELECT o."ORD_Id", o."ORD_CUS_Id", o."ORD_Number", o."ORD_Status", o."ORD_Total",
       o."ORD_ShipAddress", o."ORD_CreatedAt", c."CUS_Email"
FROM "Order" o
JOIN "Customer" c ON c."CUS_Id" = o."ORD_CUS_Id"
"""

_SELECT_ITEM = """
SELECT i."ORI_Id", i."ORI_ORD_Id", i."ORI_PRD_Id", i."ORI_Quantity",
       i."ORI_UnitPrice", i."ORI_LineTotal", p."PRD_Name", p."PRD_Sku"
FROM "OrderItem" i
JOIN "Product" p ON p."PRD_Id" = i."ORI_PRD_Id"
"""


class OrderRepository:
    def __init__(self, db: Db):
        self.db = db

    def list_for_customer(self, cus_id: int) -> list[Order]:
        return self.db.query(
            OrderMapper.from_row,
            f'{_SELECT_ORDER} WHERE o."ORD_CUS_Id" = :cus_id ORDER BY o."ORD_CreatedAt" DESC',
            cus_id=cus_id,
        )

    def list_all(self, status: OrderStatus | None = None) -> list[Order]:
        if status:
            return self.db.query(
                OrderMapper.from_row,
                f'{_SELECT_ORDER} WHERE o."ORD_Status" = :status ORDER BY o."ORD_CreatedAt" DESC',
                status=status,
            )
        return self.db.query(OrderMapper.from_row, f'{_SELECT_ORDER} ORDER BY o."ORD_CreatedAt" DESC')

    def get(self, ord_id: int) -> Order | None:
        return self.db.query_one(
            OrderMapper.from_row, f'{_SELECT_ORDER} WHERE o."ORD_Id" = :ord_id', ord_id=ord_id
        )

    def get_items(self, ord_id: int) -> list[OrderItem]:
        return self.db.query(
            OrderItemMapper.from_row,
            f'{_SELECT_ITEM} WHERE i."ORI_ORD_Id" = :ord_id ORDER BY i."ORI_Id"',
            ord_id=ord_id,
        )

    def create(
        self, *, cus_id: int, number: str, total: Decimal, ship_address: str
    ) -> int:
        return self.db.scalar(
            """INSERT INTO "Order" ("ORD_CUS_Id", "ORD_Number", "ORD_Status", "ORD_Total", "ORD_ShipAddress")
               VALUES (:cus_id, :number, 'Pending', :total, :address)
               RETURNING "ORD_Id" """,
            cus_id=cus_id,
            number=number,
            total=total,
            address=ship_address,
        )

    def add_item(
        self, *, ord_id: int, prd_id: int, quantity: int, unit_price: Decimal
    ) -> None:
        self.db.execute(
            """INSERT INTO "OrderItem" ("ORI_ORD_Id", "ORI_PRD_Id", "ORI_Quantity", "ORI_UnitPrice", "ORI_LineTotal")
               VALUES (:ord_id, :prd_id, :qty, :price, :line_total)""",
            ord_id=ord_id,
            prd_id=prd_id,
            qty=quantity,
            price=unit_price,
            line_total=unit_price * quantity,
        )

    def update_status(self, ord_id: int, status: OrderStatus) -> None:
        self.db.execute(
            'UPDATE "Order" SET "ORD_Status" = :status WHERE "ORD_Id" = :ord_id',
            ord_id=ord_id,
            status=status,
        )
