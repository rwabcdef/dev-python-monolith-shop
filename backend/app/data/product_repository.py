from app.data.db import Db
from app.models import Product, ProductIn, ProductSort

_SELECT = """
SELECT p."PRD_Id", p."PRD_CAT_Id", p."PRD_Sku", p."PRD_Name", p."PRD_Desc",
       p."PRD_Price", p."PRD_Stock", p."PRD_ImageUrl", p."PRD_IsActive",
       p."PRD_CreatedAt", p."PRD_UpdatedAt", c."CAT_Name"
FROM "Product" p
JOIN "Category" c ON c."CAT_Id" = p."PRD_CAT_Id"
"""

# Whitelist: user input picks a key, never raw SQL.
_ORDER_BY: dict[str, str] = {
    "name": 'p."PRD_Name"',
    "price_asc": 'p."PRD_Price", p."PRD_Name"',
    "price_desc": 'p."PRD_Price" DESC, p."PRD_Name"',
    "newest": 'p."PRD_CreatedAt" DESC, p."PRD_Id" DESC',
}


class ProductRepository:
    def __init__(self, db: Db):
        self.db = db

    def search(
        self,
        *,
        category_id: int | None,
        text: str | None,
        include_inactive: bool,
        sort: ProductSort,
        limit: int,
        offset: int,
    ) -> tuple[list[Product], int]:
        where: list[str] = []
        params: dict = {}
        if category_id is not None:
            where.append('p."PRD_CAT_Id" = :category_id')
            params["category_id"] = category_id
        if text:
            where.append(
                '(p."PRD_Name" ILIKE :text OR p."PRD_Desc" ILIKE :text OR p."PRD_Sku" ILIKE :text)'
            )
            params["text"] = f"%{text}%"
        if not include_inactive:
            where.append('p."PRD_IsActive"')
        clause = f"WHERE {' AND '.join(where)}" if where else ""

        total = self.db.scalar(f'SELECT COUNT(*) FROM "Product" p {clause}', **params)
        items = self.db.query(
            Product,
            f"{_SELECT} {clause} ORDER BY {_ORDER_BY[sort]} LIMIT :limit OFFSET :offset",
            **params,
            limit=limit,
            offset=offset,
        )
        return items, total

    def get(self, prd_id: int) -> Product | None:
        return self.db.query_one(
            Product, f'{_SELECT} WHERE p."PRD_Id" = :prd_id', prd_id=prd_id
        )

    def get_by_sku(self, sku: str) -> Product | None:
        return self.db.query_one(
            Product, f'{_SELECT} WHERE lower(p."PRD_Sku") = lower(:sku)', sku=sku
        )

    def create(self, data: ProductIn) -> Product:
        prd_id = self.db.scalar(
            """INSERT INTO "Product" ("PRD_CAT_Id", "PRD_Sku", "PRD_Name", "PRD_Desc",
                   "PRD_Price", "PRD_Stock", "PRD_ImageUrl", "PRD_IsActive")
               VALUES (:cat_id, :sku, :name, :desc, :price, :stock, :image, :active)
               RETURNING "PRD_Id" """,
            **self._params(data),
        )
        return self.get(prd_id)

    def update(self, prd_id: int, data: ProductIn) -> Product | None:
        updated = self.db.execute(
            """UPDATE "Product" SET
                   "PRD_CAT_Id" = :cat_id, "PRD_Sku" = :sku, "PRD_Name" = :name,
                   "PRD_Desc" = :desc, "PRD_Price" = :price, "PRD_Stock" = :stock,
                   "PRD_ImageUrl" = :image, "PRD_IsActive" = :active,
                   "PRD_UpdatedAt" = now()
               WHERE "PRD_Id" = :prd_id""",
            prd_id=prd_id,
            **self._params(data),
        )
        return self.get(prd_id) if updated else None

    def delete(self, prd_id: int) -> bool:
        return self.db.execute(
            'DELETE FROM "Product" WHERE "PRD_Id" = :prd_id', prd_id=prd_id
        ) > 0

    def has_order_items(self, prd_id: int) -> bool:
        return self.db.scalar(
            'SELECT EXISTS (SELECT 1 FROM "OrderItem" WHERE "ORI_PRD_Id" = :prd_id)',
            prd_id=prd_id,
        )

    def decrement_stock(self, prd_id: int, quantity: int) -> bool:
        """Atomically take stock; False if there is not enough."""
        return self.db.execute(
            """UPDATE "Product" SET "PRD_Stock" = "PRD_Stock" - :qty, "PRD_UpdatedAt" = now()
               WHERE "PRD_Id" = :prd_id AND "PRD_Stock" >= :qty""",
            prd_id=prd_id,
            qty=quantity,
        ) == 1

    def increment_stock(self, prd_id: int, quantity: int) -> None:
        self.db.execute(
            """UPDATE "Product" SET "PRD_Stock" = "PRD_Stock" + :qty, "PRD_UpdatedAt" = now()
               WHERE "PRD_Id" = :prd_id""",
            prd_id=prd_id,
            qty=quantity,
        )

    @staticmethod
    def _params(data: ProductIn) -> dict:
        return {
            "cat_id": data.PRD_CAT_Id,
            "sku": data.PRD_Sku,
            "name": data.PRD_Name,
            "desc": data.PRD_Desc,
            "price": data.PRD_Price,
            "stock": data.PRD_Stock,
            "image": data.PRD_ImageUrl,
            "active": data.PRD_IsActive,
        }
