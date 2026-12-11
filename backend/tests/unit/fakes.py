"""In-memory stand-ins for the data-layer repositories.

They implement the same methods as app/data/*_repository.py, so services can
be unit-tested without a database.
"""
from datetime import UTC, datetime
from decimal import Decimal

from app.models import Category, CategoryIn, Customer, CustomerUpdate, Order, OrderItem, Product, ProductIn


class FakeCategoryRepository:
    def __init__(self, products: "FakeProductRepository | None" = None):
        self.rows: dict[int, Category] = {}
        self.products = products
        self._next = 1

    def add(self, name: str) -> Category:
        cat = Category(CAT_Id=self._next, CAT_Name=name)
        self.rows[cat.CAT_Id] = cat
        self._next += 1
        return cat

    def list_all(self):
        return sorted(self.rows.values(), key=lambda c: c.CAT_Name)

    def get(self, cat_id):
        return self.rows.get(cat_id)

    def get_by_name(self, name):
        return next((c for c in self.rows.values() if c.CAT_Name.lower() == name.lower()), None)

    def create(self, data: CategoryIn):
        cat = self.add(data.CAT_Name)
        cat.CAT_Desc = data.CAT_Desc
        return cat

    def update(self, cat_id, data: CategoryIn):
        cat = self.rows[cat_id]
        cat.CAT_Name, cat.CAT_Desc = data.CAT_Name, data.CAT_Desc
        return cat

    def delete(self, cat_id):
        return self.rows.pop(cat_id, None) is not None

    def product_count(self, cat_id):
        if self.products is None:
            return 0
        return sum(1 for p in self.products.rows.values() if p.PRD_CAT_Id == cat_id)


class FakeProductRepository:
    def __init__(self):
        self.rows: dict[int, Product] = {}
        self.ordered: set[int] = set()
        self._next = 1

    def add(self, name, price, stock, cat_id=1, active=True, sku=None) -> Product:
        prd = Product(
            PRD_Id=self._next, PRD_CAT_Id=cat_id, PRD_Sku=sku or f"SKU-{self._next}",
            PRD_Name=name, PRD_Price=Decimal(str(price)), PRD_Stock=stock, PRD_IsActive=active,
        )
        self.rows[prd.PRD_Id] = prd
        self._next += 1
        return prd

    def search(self, *, category_id, text, include_inactive, sort, limit, offset):
        items = [
            p for p in self.rows.values()
            if (category_id is None or p.PRD_CAT_Id == category_id)
            and (not text or text.lower() in p.PRD_Name.lower())
            and (include_inactive or p.PRD_IsActive)
        ]
        items.sort(key=lambda p: p.PRD_Name)
        return items[offset:offset + limit], len(items)

    def get(self, prd_id):
        p = self.rows.get(prd_id)
        return p.model_copy() if p else None

    def get_by_sku(self, sku):
        return next((p for p in self.rows.values() if p.PRD_Sku.lower() == sku.lower()), None)

    def create(self, data: ProductIn):
        prd = Product(PRD_Id=self._next, **data.model_dump())
        self.rows[prd.PRD_Id] = prd
        self._next += 1
        return prd

    def update(self, prd_id, data: ProductIn):
        self.rows[prd_id] = Product(PRD_Id=prd_id, **data.model_dump())
        return self.rows[prd_id]

    def delete(self, prd_id):
        return self.rows.pop(prd_id, None) is not None

    def has_order_items(self, prd_id):
        return prd_id in self.ordered

    def decrement_stock(self, prd_id, quantity):
        p = self.rows[prd_id]
        if p.PRD_Stock < quantity:
            return False
        p.PRD_Stock -= quantity
        return True

    def increment_stock(self, prd_id, quantity):
        self.rows[prd_id].PRD_Stock += quantity


class FakeCustomerRepository:
    def __init__(self):
        self.rows: dict[int, Customer] = {}
        self._next = 1

    def add(self, email, first="Test", last="User", address=None, keycloak_id=None) -> Customer:
        cus = Customer(
            CUS_Id=self._next, CUS_Email=email, CUS_FirstName=first, CUS_LastName=last,
            CUS_Address=address, CUS_KeycloakId=keycloak_id,
        )
        self.rows[cus.CUS_Id] = cus
        self._next += 1
        return cus

    def list_all(self):
        return list(self.rows.values())

    def get(self, cus_id):
        return self.rows.get(cus_id)

    def get_by_keycloak_id(self, keycloak_id):
        return next((c for c in self.rows.values() if c.CUS_KeycloakId == keycloak_id), None)

    def get_by_email(self, email):
        return next((c for c in self.rows.values() if c.CUS_Email.lower() == email.lower()), None)

    def create(self, *, email, first_name, last_name, keycloak_id):
        return self.add(email, first_name, last_name, keycloak_id=keycloak_id)

    def link_keycloak_id(self, cus_id, keycloak_id):
        self.rows[cus_id].CUS_KeycloakId = keycloak_id
        return self.rows[cus_id]

    def update(self, cus_id, data: CustomerUpdate):
        cus = self.rows[cus_id]
        for k, v in data.model_dump().items():
            setattr(cus, k, v)
        return cus


class FakeOrderRepository:
    def __init__(self, products: FakeProductRepository):
        self.orders: dict[int, Order] = {}
        self.items: dict[int, list[OrderItem]] = {}
        self.products = products
        self._next_order = 1
        self._next_item = 1

    def list_for_customer(self, cus_id):
        return [o for o in self.orders.values() if o.ORD_CUS_Id == cus_id]

    def list_all(self, status=None):
        return [o for o in self.orders.values() if status is None or o.ORD_Status == status]

    def get(self, ord_id):
        o = self.orders.get(ord_id)
        return o.model_copy() if o else None

    def get_items(self, ord_id):
        return list(self.items.get(ord_id, []))

    def create(self, *, cus_id, number, total, ship_address):
        ord_id = self._next_order
        self._next_order += 1
        self.orders[ord_id] = Order(
            ORD_Id=ord_id, ORD_CUS_Id=cus_id, ORD_Number=number, ORD_Status="Pending",
            ORD_Total=total, ORD_ShipAddress=ship_address, ORD_CreatedAt=datetime.now(UTC),
        )
        return ord_id

    def add_item(self, *, ord_id, prd_id, quantity, unit_price):
        self.items.setdefault(ord_id, []).append(OrderItem(
            ORI_Id=self._next_item, ORI_ORD_Id=ord_id, ORI_PRD_Id=prd_id, ORI_Quantity=quantity,
            ORI_UnitPrice=unit_price, ORI_LineTotal=unit_price * quantity,
            PRD_Name=self.products.rows[prd_id].PRD_Name,
        ))
        self._next_item += 1

    def update_status(self, ord_id, status):
        self.orders[ord_id].ORD_Status = status
