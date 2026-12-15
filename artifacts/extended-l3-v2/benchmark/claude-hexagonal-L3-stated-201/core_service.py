import uuid

from core_domain import Order, OrderItem
from core_exceptions import OrderValidationError, OrderNotFoundError
from core_repository import OrderRepositoryInterface
from ports_input import PlaceOrderPort
from ports_output import NotificationPort


class OrderService(PlaceOrderPort):
    """Application core service implementing the order placement use case.

    Coordinates domain entities, persistence and notification through
    core-defined and port-defined interfaces without depending on any
    concrete adapter implementation.

    properties: core-business-logic
    """

    def __init__(self, repository: OrderRepositoryInterface, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def place_order(self, customer_id, items):
        if not items:
            raise OrderValidationError("An order must contain at least one item.")

        order_items = []
        for entry in items:
            quantity = entry.get("quantity", 0)
            unit_price = entry.get("unit_price", 0)
            if quantity <= 0 or unit_price < 0:
                raise OrderValidationError("Invalid item quantity or unit price.")
            order_items.append(OrderItem(entry["product_id"], quantity, unit_price))

        order_id = str(uuid.uuid4())
        order = Order(order_id, customer_id, order_items)
        order.confirm()

        self._repository.save(order)
        self._notifier.notify(
            order.order_id,
            "Order {} confirmed for {:.2f}".format(order.order_id, order.total),
        )

        return {
            "order_id": order.order_id,
            "status": order.status.value,
            "total": order.total,
        }

    def get_order(self, order_id):
        order = self._repository.find_by_id(order_id)
        if order is None:
            raise OrderNotFoundError("Order {} not found.".format(order_id))
        return order