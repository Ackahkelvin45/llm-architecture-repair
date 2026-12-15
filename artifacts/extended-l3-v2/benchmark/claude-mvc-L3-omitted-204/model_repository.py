"""In-memory repositories acting as the persistence layer for the model."""


class InMemoryUserRepository:
    """Stores User entities in memory and provides basic lookup operations."""

    def __init__(self):
        self._users = {}
        self._next_id = 1

    def add(self, username, email, balance=0.0):
        """Create and store a new user, returning it."""
        from model_entities import User
        user = User(self._next_id, username, email, balance)
        self._users[user.user_id] = user
        self._next_id += 1
        return user

    def get(self, user_id):
        """Return a user by id or None."""
        return self._users.get(user_id)

    def find_by_username(self, username):
        """Return a user matching the given username, or None."""
        for user in self._users.values():
            if user.username == username:
                return user
        return None

    def save(self, user):
        """Persist an already-existing user's state."""
        self._users[user.user_id] = user


class InMemoryProductRepository:
    """Stores Product entities in memory and provides basic lookup operations."""

    def __init__(self):
        self._products = {}
        self._next_id = 1

    def add(self, name, price, stock):
        """Create and store a new product, returning it."""
        from model_entities import Product
        product = Product(self._next_id, name, price, stock)
        self._products[product.product_id] = product
        self._next_id += 1
        return product

    def get(self, product_id):
        """Return a product by id or None."""
        return self._products.get(product_id)

    def save(self, product):
        """Persist an already-existing product's state."""
        self._products[product.product_id] = product


class InMemoryOrderRepository:
    """Stores Order entities in memory and provides basic lookup operations."""

    def __init__(self):
        self._orders = {}
        self._next_id = 1

    def add(self, user_id, items):
        """Create and store a new order, returning it."""
        from model_entities import Order
        order = Order(self._next_id, user_id, items)
        self._orders[order.order_id] = order
        self._next_id += 1
        return order

    def get(self, order_id):
        """Return an order by id or None."""
        return self._orders.get(order_id)

    def list_for_user(self, user_id):
        """Return all orders belonging to the given user."""
        return [o for o in self._orders.values() if o.user_id == user_id]