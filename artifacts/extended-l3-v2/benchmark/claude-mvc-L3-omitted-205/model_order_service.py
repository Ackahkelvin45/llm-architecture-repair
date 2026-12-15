from model_repository import ProductRepository, OrderRepository, UserRepository
from model_validators import OrderValidator
from model_entities import OrderItem, OrderStatus
from model_exceptions import InsufficientStockError


class OrderService:
    """Holds the business logic for placing and retrieving customer orders."""

    def __init__(self, product_repository: ProductRepository, order_repository: OrderRepository,
                 user_repository: UserRepository, validator: OrderValidator = None):
        self._products = product_repository
        self._orders = order_repository
        self._users = user_repository
        self._validator = validator or OrderValidator()

    def place_order(self, user_id, items):
        self._validator.validate(user_id, items)
        # ensure the user actually exists before touching any stock
        self._users.get(user_id)

        order_items = []
        for entry in items:
            product = self._products.get(entry["product_id"])
            quantity = entry["quantity"]
            if product.stock < quantity:
                raise InsufficientStockError(
                    f"Insufficient stock for product '{product.name}': "
                    f"requested {quantity}, available {product.stock}"
                )
            order_items.append(OrderItem(product.product_id, quantity, product.price))

        # all items validated against stock, now commit the deduction
        for entry, item in zip(items, order_items):
            product = self._products.get(entry["product_id"])
            product.stock -= item.quantity
            self._products.save(product)

        return self._orders.add(user_id, order_items, OrderStatus.CONFIRMED)

    def get_order(self, order_id):
        return self._orders.get(order_id)