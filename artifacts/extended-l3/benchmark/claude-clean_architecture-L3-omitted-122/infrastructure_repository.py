"""In-memory implementations of the domain repository ports."""

from domain_repository import OrderRepository, CustomerRepository, ProductRepository


class InMemoryOrderRepository(OrderRepository):
    """In-memory implementation of the OrderRepository port for persistence."""

    def __init__(self):
        self._orders = {}
        self._counter = 0

    def save(self, order):
        self._orders[order.order_id] = order

    def get(self, order_id):
        return self._orders.get(order_id)

    def next_identity(self):
        self._counter += 1
        return f"ORD-{self._counter:06d}"


class InMemoryCustomerRepository(CustomerRepository):
    """In-memory implementation of the CustomerRepository port."""

    def __init__(self, customers=None):
        self._customers = customers or {}

    def get(self, customer_id):
        return self._customers.get(customer_id)

    def add(self, customer):
        """Adds a customer to the in-memory store (test/seed helper)."""
        self._customers[customer.customer_id] = customer


class InMemoryProductRepository(ProductRepository):
    """In-memory implementation of the ProductRepository port."""

    def __init__(self, products=None):
        self._products = products or {}

    def get(self, product_id):
        return self._products.get(product_id)

    def save(self, product):
        self._products[product.product_id] = product

    def add(self, product):
        """Adds a product to the in-memory store (test/seed helper)."""
        self._products[product.product_id] = product