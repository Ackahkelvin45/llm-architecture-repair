"""In-memory implementations of the domain repository interfaces.

These stand in for a real database and are suitable for tests and
demonstrations while satisfying the contracts defined in the domain
layer.
"""

from domain_repositories import ProductRepository, CustomerRepository, OrderRepository


class InMemoryProductRepository(ProductRepository):
    """Stores Product entities in a simple in-memory dictionary."""

    def __init__(self):
        self._products = {}

    def seed(self, product) -> None:
        self._products[product.product_id] = product

    def get_by_id(self, product_id: str):
        return self._products.get(product_id)

    def save(self, product) -> None:
        self._products[product.product_id] = product


class InMemoryCustomerRepository(CustomerRepository):
    """Stores Customer entities in a simple in-memory dictionary."""

    def __init__(self):
        self._customers = {}

    def seed(self, customer) -> None:
        self._customers[customer.customer_id] = customer

    def get_by_id(self, customer_id: str):
        return self._customers.get(customer_id)


class InMemoryOrderRepository(OrderRepository):
    """Stores Order entities in a simple in-memory dictionary."""

    def __init__(self):
        self._orders = {}

    def save(self, order) -> None:
        self._orders[order.order_id] = order

    def get_by_id(self, order_id: str):
        return self._orders.get(order_id)

    def list_by_customer(self, customer_id: str):
        return [order for order in self._orders.values() if order.customer_id == customer_id]