"""Business logic layer for placing and retrieving orders."""

from model_validators import OrderValidator
from model_exceptions import InsufficientStockError


class OrderService:
    """Holds the business logic for placing orders and reserving stock."""

    def __init__(self, order_repository, product_repository, user_repository, validator=None):
        self._orders = order_repository
        self._products = product_repository
        self._users = user_repository
        self._validator = validator or OrderValidator()

    def place_order(self, user_id, items_payload):
        self._validator.validate(items_payload)
        user = self._users.get(user_id)

        from model_entities import OrderItem
        order_items = []
        for entry in items_payload:
            product = self._products.get(entry["product_id"])
            quantity = entry["quantity"]
            if quantity > product.stock:
                raise InsufficientStockError(f"insufficient stock for {product.name}")
            product.reserve_stock(quantity)
            order_items.append(OrderItem(product, quantity))

        order = self._orders.add(user, order_items)
        order.confirm()
        return order

    def get_order(self, order_id):
        return self._orders.get(order_id)

    def list_orders_for_user(self, user_id):
        return self._orders.list_for_user(user_id)