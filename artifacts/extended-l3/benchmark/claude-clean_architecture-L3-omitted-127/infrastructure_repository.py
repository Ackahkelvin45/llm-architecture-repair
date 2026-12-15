"""In-memory implementations of domain repository ports."""

from domain_repositories import OrderRepository, CustomerRepository
from domain_entities import Customer


class InMemoryOrderRepository(OrderRepository):
    """Stores Order aggregates in a process-local dictionary."""

    def __init__(self):
        self._orders = {}

    def save(self, order) -> None:
        self._orders[order.order_id] = order

    def get_by_id(self, order_id: str):
        return self._orders.get(order_id)

    def list_by_customer(self, customer_id: str):
        return [o for o in self._orders.values() if o.customer_id == customer_id]


class InMemoryCustomerRepository(CustomerRepository):
    """Stores Customer entities in a process-local dictionary, seeded with demo data."""

    def __init__(self):
        self._customers = {
            "cust-1": Customer("cust-1", "Alice", "alice@example.com"),
            "cust-2": Customer("cust-2", "Bob", "bob@example.com"),
        }

    def get_by_id(self, customer_id: str):
        return self._customers.get(customer_id)