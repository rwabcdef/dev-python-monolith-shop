import secrets
from collections import OrderedDict
from collections.abc import Callable
from datetime import UTC, datetime
from decimal import Decimal

from app.data.order_repository import OrderRepository
from app.data.product_repository import ProductRepository
from app.models import CurrentUser, Order, OrderCreate, OrderStatus
from app.services.customer_service import CustomerService
from app.services.errors import BusinessRuleError, NotFoundError

# Which status an order may move to from its current one.
ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "Pending": {"Paid", "Cancelled"},
    "Paid": {"Shipped", "Cancelled"},
    "Shipped": {"Delivered"},
    "Delivered": set(),
    "Cancelled": set(),
}


def new_order_number() -> str:
    return f"ORD-{datetime.now(UTC):%Y%m%d}-{secrets.token_hex(3).upper()}"


class OrderService:
    def __init__(
        self,
        orders: OrderRepository,
        products: ProductRepository,
        customers: CustomerService,
        number_factory: Callable[[], str] = new_order_number,
    ):
        self.orders = orders
        self.products = products
        self.customers = customers
        self.number_factory = number_factory

    # ------------------------------------------------------------ queries
    def list_mine(self, user: CurrentUser) -> list[Order]:
        customer = self.customers.get_or_create_for_user(user)
        return self.orders.list_for_customer(customer.CUS_Id)

    def list_all(self, status: OrderStatus | None = None) -> list[Order]:
        return self.orders.list_all(status)

    def get_for_user(self, user: CurrentUser, ord_id: int) -> Order:
        order = self._load(ord_id)
        if not user.is_admin:
            customer = self.customers.get_or_create_for_user(user)
            if order.ORD_CUS_Id != customer.CUS_Id:
                # Same answer as "missing" so ids of other people's orders don't leak.
                raise NotFoundError(f"Order {ord_id} not found")
        return order

    # ----------------------------------------------------------- commands
    def place_order(self, user: CurrentUser, data: OrderCreate) -> Order:
        customer = self.customers.get_or_create_for_user(user)
        ship_address = (data.ORD_ShipAddress or customer.CUS_Address or "").strip()
        if not ship_address:
            raise BusinessRuleError("A shipping address is required")

        # Merge duplicate lines for the same product.
        quantities: OrderedDict[int, int] = OrderedDict()
        for line in data.items:
            quantities[line.ORI_PRD_Id] = quantities.get(line.ORI_PRD_Id, 0) + line.ORI_Quantity

        lines: list[tuple[int, int, Decimal]] = []
        for prd_id, qty in quantities.items():
            product = self.products.get(prd_id)
            if product is None or not product.PRD_IsActive:
                raise BusinessRuleError(f"Product {prd_id} is not available")
            # Stock is taken atomically in SQL; if any line fails the whole
            # request transaction rolls back.
            if not self.products.decrement_stock(prd_id, qty):
                raise BusinessRuleError(
                    f"Not enough stock for '{product.PRD_Name}' (requested {qty})"
                )
            lines.append((prd_id, qty, product.PRD_Price))

        total = sum((price * qty for _, qty, price in lines), Decimal("0"))
        ord_id = self.orders.create(
            cus_id=customer.CUS_Id,
            number=self.number_factory(),
            total=total,
            ship_address=ship_address,
        )
        for prd_id, qty, price in lines:
            self.orders.add_item(ord_id=ord_id, prd_id=prd_id, quantity=qty, unit_price=price)
        return self._load(ord_id)

    def pay(self, user: CurrentUser, ord_id: int) -> Order:
        """Simulated payment: the owner moves a Pending order to Paid."""
        order = self.get_for_user(user, ord_id)
        return self._transition(order, "Paid")

    def cancel(self, user: CurrentUser, ord_id: int) -> Order:
        order = self.get_for_user(user, ord_id)
        return self._transition(order, "Cancelled")

    def change_status(self, ord_id: int, status: OrderStatus) -> Order:
        """Admin: move an order along its lifecycle."""
        return self._transition(self._load(ord_id), status)

    # ----------------------------------------------------------- helpers
    def _transition(self, order: Order, new_status: OrderStatus) -> Order:
        if new_status not in ALLOWED_TRANSITIONS[order.ORD_Status]:
            raise BusinessRuleError(
                f"Order {order.ORD_Number} cannot go from {order.ORD_Status} to {new_status}"
            )
        if new_status == "Cancelled":
            for item in order.items:
                self.products.increment_stock(item.ORI_PRD_Id, item.ORI_Quantity)
        self.orders.update_status(order.ORD_Id, new_status)
        return self._load(order.ORD_Id)

    def _load(self, ord_id: int) -> Order:
        order = self.orders.get(ord_id)
        if order is None:
            raise NotFoundError(f"Order {ord_id} not found")
        order.items = self.orders.get_items(ord_id)
        return order
