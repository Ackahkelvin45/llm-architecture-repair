"""Business logic for placing and managing orders."""

from model_entities import OrderItem
from model_events import OrderStatus
from model_validators import OrderPlacementValidator


class OrderService:
    """Encapsulates the core use cases for the order placement feature."""

    def __init__(self, order_repository, product_repository, user_repository,
                 event_log, validator=None):
        self._orders = order_repository
        self._products = product_repository
        self._users = user_repository
        self._event_log = event_log
        self._validator = validator or OrderPlacementValidator()

    def place_order(self, user_id, requested_items):
        user = self._users.get(user_id)
        if user is None:
            raise LookupError(f"user {user_id} not found")

        self._validator.validate(requested_items, self._products)

        items = []
        for product_id, quantity in requested_items:
            product = self._products.get(product_id)
            product.reduce_stock(quantity)
            items.append(OrderItem(product_id, quantity, product.price))

        order = self._orders.add(user_id, items, OrderStatus.CONFIRMED)
        self._event_log.record(order.order_id, "ORDER_PLACED")
        return order

    def get_order(self, order_id):
        order = self._orders.get(order_id)
        if order is None:
            raise LookupError(f"order {order_id} not found")
        return order

    def cancel_order(self, order_id):
        order = self.get_order(order_id)
        if order.status == OrderStatus.CANCELLED:
            raise ValueError("order already cancelled")
        for item in order.items:
            product = self._products.get(item.product_id)
            if product is not None:
                product.stock += item.quantity
        order.status = OrderStatus.CANCELLED
        self._orders.save(order)
        self._event_log.record(order.order_id, "ORDER_CANCELLED")
        return order

    def order_history(self, order_id):
        return self._event_log.history_for(order_id)