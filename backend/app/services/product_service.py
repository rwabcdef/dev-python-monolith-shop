from app.data.category_repository import CategoryRepository
from app.data.product_repository import ProductRepository
from app.models import PagedResult, Product, ProductIn, ProductSort
from app.services.errors import BusinessRuleError, ConflictError, NotFoundError

MAX_PAGE_SIZE = 100


class ProductService:
    def __init__(self, products: ProductRepository, categories: CategoryRepository):
        self.products = products
        self.categories = categories

    def search(
        self,
        *,
        category_id: int | None = None,
        search: str | None = None,
        page: int = 1,
        page_size: int = 12,
        sort: ProductSort = "name",
        include_inactive: bool = False,
    ) -> PagedResult[Product]:
        page = max(page, 1)
        page_size = min(max(page_size, 1), MAX_PAGE_SIZE)
        items, total = self.products.search(
            category_id=category_id,
            text=(search or "").strip() or None,
            include_inactive=include_inactive,
            sort=sort,
            limit=page_size,
            offset=(page - 1) * page_size,
        )
        return PagedResult[Product](items=items, total=total, page=page, pageSize=page_size)

    def get(self, prd_id: int, include_inactive: bool = False) -> Product:
        product = self.products.get(prd_id)
        if product is None or (not product.PRD_IsActive and not include_inactive):
            raise NotFoundError(f"Product {prd_id} not found")
        return product

    def create(self, data: ProductIn) -> Product:
        self._validate(data)
        return self.products.create(data)

    def update(self, prd_id: int, data: ProductIn) -> Product:
        self.get(prd_id, include_inactive=True)
        self._validate(data, except_id=prd_id)
        return self.products.update(prd_id, data)

    def delete(self, prd_id: int) -> None:
        self.get(prd_id, include_inactive=True)
        if self.products.has_order_items(prd_id):
            raise BusinessRuleError(
                "Product appears on orders and cannot be deleted; set PRD_IsActive=false instead"
            )
        self.products.delete(prd_id)

    def _validate(self, data: ProductIn, except_id: int | None = None) -> None:
        if self.categories.get(data.PRD_CAT_Id) is None:
            raise BusinessRuleError(f"Category {data.PRD_CAT_Id} does not exist")
        existing = self.products.get_by_sku(data.PRD_Sku)
        if existing is not None and existing.PRD_Id != except_id:
            raise ConflictError(f"SKU '{data.PRD_Sku}' is already used")
