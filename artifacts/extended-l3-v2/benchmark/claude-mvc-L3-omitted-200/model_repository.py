"""In-memory repository implementations acting as the persistence layer."""

from model_entities import User, Product, Order


class InMemoryUserRepository:
    """Stores and retrieves User entities using an in-memory dictionary."""

    def __init__(self):
        self._users = {}
        self._next_id = 1

    def add(self, username, email):
        user = User(self._next_id, username, email)
        self._users[user.user_id] = user
        self._next_id += 1
        return user

    def get(self, user_id):
        return self._users.get(user_id)

    def find_by_username(self, username):
        for user in self._users.values():
            if user.username == username:
                return user
        return None


class InMemoryProductRepository:
    """Stores and retrieves Product entities using an in-memory dictionary."""

    def __init__(self):
        self._products = {}

    def add(self, product_id, name, price, stock):
        product = Product(product_id, name, price, stock)
        self._products[product_id] = product
        return product

    def get(self, product_id):
        return self._products.get(product_id)

    def all(self):
        return list(self._products.values())


class InMemoryOrderRepository:
    """Stores and retrieves Order aggregates using an in-memory dictionary."""

    def __init__(self):
        self._orders = {}
        self._next_id = 1

    def add(self, user_id, items, status):
        order = Order(self._next_id, user_id, items, status)
        self._orders[order.order_id] = order
        self._next_id += 1
        return order

    def get(self, order_id):
        return self._orders.get(order_id)

    def list_by_user(self, user_id):
        return [o for o in self._orders.values() if o.user_id == user_id]

    def save(self, order):
        self._orders[order.order_id] = order