from app.data.db import Db
from app.data.mappers import CategoryMapper
from app.models import Category, CategoryIn

_COLUMNS = '"CAT_Id", "CAT_Name", "CAT_Desc", "CAT_CreatedAt"'


class CategoryRepository:
    def __init__(self, db: Db):
        self.db = db

    def list_all(self) -> list[Category]:
        return self.db.query(
            CategoryMapper.from_row, f'SELECT {_COLUMNS} FROM "Category" ORDER BY "CAT_Name"'
        )

    def get(self, cat_id: int) -> Category | None:
        return self.db.query_one(
            CategoryMapper.from_row,
            f'SELECT {_COLUMNS} FROM "Category" WHERE "CAT_Id" = :cat_id',
            cat_id=cat_id,
        )

    def get_by_name(self, name: str) -> Category | None:
        return self.db.query_one(
            CategoryMapper.from_row,
            f'SELECT {_COLUMNS} FROM "Category" WHERE lower("CAT_Name") = lower(:name)',
            name=name,
        )

    def create(self, data: CategoryIn) -> Category:
        return self.db.query_one(
            CategoryMapper.from_row,
            f"""INSERT INTO "Category" ("CAT_Name", "CAT_Desc")
                VALUES (:CAT_Name, :CAT_Desc)
                RETURNING {_COLUMNS}""",
            **CategoryMapper.to_params(data),
        )

    def update(self, cat_id: int, data: CategoryIn) -> Category | None:
        return self.db.query_one(
            CategoryMapper.from_row,
            f"""UPDATE "Category" SET "CAT_Name" = :CAT_Name, "CAT_Desc" = :CAT_Desc
                WHERE "CAT_Id" = :cat_id
                RETURNING {_COLUMNS}""",
            cat_id=cat_id,
            **CategoryMapper.to_params(data),
        )

    def delete(self, cat_id: int) -> bool:
        return self.db.execute(
            'DELETE FROM "Category" WHERE "CAT_Id" = :cat_id', cat_id=cat_id
        ) > 0

    def product_count(self, cat_id: int) -> int:
        return self.db.scalar(
            'SELECT COUNT(*) FROM "Product" WHERE "PRD_CAT_Id" = :cat_id',
            cat_id=cat_id,
        )
