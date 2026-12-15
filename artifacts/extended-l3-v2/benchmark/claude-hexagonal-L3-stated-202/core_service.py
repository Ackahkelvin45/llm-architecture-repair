"""Application service implementing order placement business logic (core layer)."""

from core_domain import Order, OrderItem
from core_exceptions import InvalidOrderError, PaymentDeclinedError
from core_ports import OrderRepositoryInterface, PaymentGatewayInterface


class OrderService:
    """Coordinates validation, payment and persistence for placing an order."""

    def __init__(self, repository: OrderRepositoryInterface,
                 payment_gateway: PaymentGatewayInterface, notifier=None):
        self._repository = repository
        self._payment_gateway = payment_gateway
        self._notifier = notifier

    def place_order(self, order_id, customer_id, item_specs):
        if not item_specs:
            raise InvalidOrderError("Order must contain at least one item")

        items = [OrderItem(product_id, quantity, unit_price)
                 for product_id, quantity, unit_price in item_specs]
        order = Order(order_id, customer_id, items)
        total = order.total_amount()

        approved = self._payment_gateway.charge(customer_id, total)
        if not approved:
            order.mark_failed()
            self._repository.save(order)
            raise PaymentDeclinedError(
                f"Payment declined for customer {customer_id}"
            )

        order.mark_paid()
        self._repository.save(order)

        if self._notifier is not None:
            self._notifier.notify(
                customer_id,
                f"Order {order_id} placed successfully, total {total}"
            )
        return order

    def get_order(self, order_id):
        return self._repository.find_by_id(order_id)