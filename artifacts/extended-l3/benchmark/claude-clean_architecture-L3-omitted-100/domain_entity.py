from domain_value_objects import Money, OrderStatus
from domain_exceptions import InvalidOrderError, InvalidTransitionError


class Customer:
    """Represents a customer capable of placing orders."""

    def __init__(self, customer_id, name, email):
        if not name:
            raise InvalidOrderError("Customer name is required")
        self.customer_id = customer_id
        self.name = name
        self.email = email


class OrderItem:
    """Represents a single line item within an order."""

    def __init__(self, product_id, quantity, unit_price: Money):
        if quantity <= 0:
            raise InvalidOrderError("Item quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root encapsulating order items and enforcing lifecycle rules."""

    def __init__(self, order_id, customer: Customer):
        self.order_id = order_id
        self.customer = customer
        self.items = []
        self.status = OrderStatus.PENDING

    def add_item(self, item: OrderItem):
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderError("Cannot modify a non-pending order")
        self.items.append(item)

    def total(self) -> Money:
        if not self.items:
            raise InvalidOrderError("Order has no items")
        currency = self.items[0].unit_price.currency
        total = Money(0, currency)
        for item in self.items:
            total = total.add(item.subtotal())
        return total

    def confirm(self):
        self._transition(OrderStatus.CONFIRMED)

    def cancel(self):
        self._transition(OrderStatus.CANCELLED)

    def _transition(self, target_status):
        if not OrderStatus.can_transition(self.status, target_status):
            raise InvalidTransitionError(
                f"Cannot transition order {self.order_id} from {self.status} to {target_status}"
            )
        self.status = target_status