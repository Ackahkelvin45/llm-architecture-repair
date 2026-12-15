import itertools

from model_entities import User, Product, Order
from model_exceptions import NotFoundError


class UserRepository:
    """In-memory storage for User entities."""

    def __init__(self):
        self._users = {}
        self._id_counter = itertools.count(1)

    def add(self, username, email, password_hash):
        user_id = next(self._id_counter)
        user = User(user_id, username, email, password_hash)
        self._users[user_id] = user
        return user

    def get(self, user_id):
        user = self._users.get(user_id)
        if user is None:
            raise NotFoundError(f"User {user_id} not found")
        return user

    def find_by_email(self, email):
        for user in self._users.values():
            if user.email == email:
                return user
        return None


class ProductRepository:
    """In-memory storage for Product entities."""

    def __init__(self):
        self._products = {}
        self._id_counter = itertools.count(1)

    def add(self, name, price, stock):
        product_id = next(self._id_counter)
        product = Product(product_id, name, price, stock)
        self._products[product_id] = product
        return product

    def get(self, product_id):
        product = self._products.get(product_id)
        if product is None:
            raise NotFoundError(f"Product {product_id} not found")
        return product

    def save(self, product):
        self._products[product.product_id] = product


class OrderRepository:
    """In-memory storage for Order entities."""

    def __init__(self):
        self._orders = {}
        self._id_counter = itertools.count(1)

    def add(self, user_id, items, status):
        order_id = next(self._id_counter)
        order = Order(order_id, user_id, items, status)
        self._orders[order_id] = order
        return order

    def get(self, order_id):
        order = self._orders.get(order_id)
        if order is None:
            raise NotFoundError(f"Order {order_id} not found")
        return order