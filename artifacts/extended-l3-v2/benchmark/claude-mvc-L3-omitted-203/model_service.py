"""Business logic services orchestrating entities, repositories and validators."""

from model_entities import User, Order, OrderItem
from model_exceptions import ValidationError, InsufficientFundsError


class UserService:
    """Holds the business logic required to register and retrieve users."""

    def __init__(self, user_repository, validator):
        self._user_repository = user_repository
        self._validator = validator

    def register_user(self, name, email, initial_balance=0.0):
        self._validator.validate_registration(name, email)
        if self._user_repository.find_by_email(email) is not None:
            raise ValidationError(f"Email {email!r} is already registered.")
        user_id = self._user_repository.next_id()
        user = User(user_id, name, email, initial_balance)
        self._user_repository.add(user)
        return user

    def get_user(self, user_id):
        return self._user_repository.get(user_id)


class OrderService:
    """Holds the business logic required to place and price orders."""

    def __init__(self, user_repository, product_repository, order_repository, validator):
        self._user_repository = user_repository
        self._product_repository = product_repository
        self._order_repository = order_repository
        self._validator = validator

    def place_order(self, user_id, items_data):
        user = self._user_repository.get(user_id)
        self._validator.validate_items(items_data)

        order_items = []
        total = 0.0
        for item in items_data:
            product = self._product_repository.get(item["product_id"])
            quantity = item["quantity"]
            self._validator.validate_stock(product, quantity)
            order_items.append(OrderItem(product.id, quantity, product.price))
            total += product.price * quantity

        if user.balance < total:
            raise InsufficientFundsError(
                f"User {user.name!r} has insufficient balance "
                f"(needs {total}, has {user.balance})."
            )

        for order_item in order_items:
            product = self._product_repository.get(order_item.product_id)
            product.stock -= order_item.quantity
            self._product_repository.save(product)

        user.balance -= total
        self._user_repository.save(user)

        order_id = self._order_repository.next_id()
        order = Order(order_id, user_id, order_items)
        order.status = "CONFIRMED"
        self._order_repository.add(order)
        return order