from app.data.category_repository import CategoryRepository
from app.models import Category, CategoryIn
from app.services.errors import BusinessRuleError, ConflictError, NotFoundError


class CategoryService:
    def __init__(self, categories: CategoryRepository):
        self.categories = categories

    def list(self) -> list[Category]:
        return self.categories.list_all()

    def get(self, cat_id: int) -> Category:
        category = self.categories.get(cat_id)
        if category is None:
            raise NotFoundError(f"Category {cat_id} not found")
        return category

    def create(self, data: CategoryIn) -> Category:
        self._ensure_unique_name(data.CAT_Name)
        return self.categories.create(data)

    def update(self, cat_id: int, data: CategoryIn) -> Category:
        self.get(cat_id)
        self._ensure_unique_name(data.CAT_Name, except_id=cat_id)
        return self.categories.update(cat_id, data)

    def delete(self, cat_id: int) -> None:
        self.get(cat_id)
        if self.categories.product_count(cat_id) > 0:
            raise BusinessRuleError("Category still has products; move or delete them first")
        self.categories.delete(cat_id)

    def _ensure_unique_name(self, name: str, except_id: int | None = None) -> None:
        existing = self.categories.get_by_name(name)
        if existing is not None and existing.CAT_Id != except_id:
            raise ConflictError(f"Category '{name}' already exists")
