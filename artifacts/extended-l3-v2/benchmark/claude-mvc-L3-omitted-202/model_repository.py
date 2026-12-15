"""In-memory repository classes providing persistence-like access to entities."""

from model_exceptions import NotFoundError


class InMemoryUserRepository:
    """Stores User entities in memory keyed by id."""

    def __init__(self):
        self._users = {}
        self._next_id = 1

    def add(self, username, email):
        from model_entities import User
        user = User(self._next_id, username, email)
        self._users[user.user_id] = user
        self._next_id += 1
        return user

    def get(self, user_id):
        if user_id not in self._users:
            raise NotFoundError(f"user {user_id} not found")
        return self._users[user_id]

    def find_by_username(self, username):
        for user in self._users.values():
            if user.username == username:
                return user
        return None


class InMemoryProductRepository:
    """Stores Product entities in memory keyed by id."""

    def __init__(self):
        self._products = {}

    def add(self, product):
        self._products[product.product_id] = product

    def get(self, product_id):
        if product_id not in self._products:
            raise NotFoundError(f"product {product_id} not found")
        return self._products[product_id]

    def all(self):
        return list(self._products.values())


class InMemoryOrderRepository:
    """Stores Order entities in memory keyed by id."""

    def __init__(self):
        self._orders = {}
        self._next_id = 1

    def add(self, user, items):
        from model_entities import Order
        order = Order(self._next_id, user, items)
        self._orders[order.order_id] = order
        self._next_id += 1
        return order

    def get(self, order_id):
        if order_id not in self._orders:
            raise NotFoundError(f"order {order_id} not found")
        return self._orders[order_id]

    def list_for_user(self, user_id):
        return [o for o in self._orders.values() if o.user.user_id == user_id]