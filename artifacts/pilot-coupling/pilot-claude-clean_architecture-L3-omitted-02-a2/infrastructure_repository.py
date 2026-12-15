from domain_repository import OrderRepository, CustomerRepository
from domain_entity import Customer


class InMemoryOrderRepository(OrderRepository):
    """In-memory implementation of the OrderRepository port, backed by a dict."""

    def __init__(self):
        self._orders = {}

    def save(self, order):
        self._orders[order.order_id] = order

    def get_by_id(self, order_id):
        return self._orders.get(order_id)

    def list_by_customer(self, customer_id):
        return [o for o in self._orders.values() if o.customer_id == customer_id]


class InMemoryCustomerRepository(CustomerRepository):
    """In-memory implementation of the CustomerRepository port with seeded data."""

    def __init__(self):
        self._customers = {
            "cust-1": Customer("cust-1", "Alice", "alice@example.com"),
            "cust-2": Customer("cust-2", "Bob", "bob@example.com"),
        }

    def get_by_id(self, customer_id):
        return self._customers.get(customer_id)