"""Business logic services orchestrating repositories, validators and entities."""

from model_entities import OrderItem
from model_exceptions import (
    UserNotFoundError,
    ProductNotFoundError,
    InsufficientStockError,
    InsufficientFundsError,
)
from model_validators import UserRegistrationValidator, OrderRequestValidator


class UserService:
    """Encapsulates business rules related to user registration and lookup."""

    def __init__(self, user_repository):
        self._repo = user_repository
        self._validator = UserRegistrationValidator()

    def register_user(self, username, email, balance=0.0):
        """Validate and register a new user, returning the created User."""
        self._validator.validate(username, email, balance)
        if self._repo.find_by_username(username):
            from model_exceptions import ValidationError
            raise ValidationError(f"username '{username}' already taken")
        return self._repo.add(username, email, balance)

    def get_user(self, user_id):
        """Return a user or raise UserNotFoundError."""
        user = self._repo.get(user_id)
        if user is None:
            raise UserNotFoundError(f"user {user_id} not found")
        return user


class OrderService:
    """Holds the core business logic for validating and placing orders."""

    def __init__(self, user_repository, product_repository, order_repository):
        self._users = user_repository
        self._products = product_repository
        self._orders = order_repository
        self._validator = OrderRequestValidator()

    def place_order(self, user_id, item_specs):
        """Validate, price, and persist an order, adjusting stock and balance."""
        self._validator.validate(user_id, item_specs)

        user = self._users.get(user_id)
        if user is None:
            raise UserNotFoundError(f"user {user_id} not found")

        order_items = []
        for spec in item_specs:
            product = self._products.get(spec["product_id"])
            if product is None:
                raise ProductNotFoundError(f"product {spec['product_id']} not found")
            quantity = spec["quantity"]
            if product.stock < quantity:
                raise InsufficientStockError(
                    f"not enough stock for product {product.product_id}"
                )
            order_items.append(OrderItem(product.product_id, quantity, product.price))

        total = sum(item.subtotal for item in order_items)
        if user.balance < total:
            raise InsufficientFundsError(f"user {user_id} has insufficient funds")

        for spec, item in zip(item_specs, order_items):
            product = self._products.get(spec["product_id"])
            product.reduce_stock(item.quantity)
            self._products.save(product)

        user.deduct_balance(total)
        self._users.save(user)

        order = self._orders.add(user_id, order_items)
        order.confirm()
        self._orders.save(order)
        return order

    def get_order(self, order_id):
        """Return an order by id, or None."""
        return self._orders.get(order_id)