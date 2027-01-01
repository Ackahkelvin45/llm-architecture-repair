"""Infrastructure layer: in-memory adapters implementing application ports."""

from domain_entity import Customer, Order
from application_repository import CustomerRepository, OrderRepository


class InMemoryCustomerRepository(CustomerRepository):
    """In-memory implementation of the CustomerRepository port."""

    def __init__(self):
        self._data: dict[str, Customer] = {}

    def add(self, customer: Customer) -> None:
        """Store a customer in memory keyed by customer id."""
        self._data[customer.customer_id] = customer

    def get(self, customer_id: str) -> Customer | None:
        """Fetch a customer by id from memory."""
        return self._data.get(customer_id)


class InMemoryOrderRepository(OrderRepository):
    """In-memory implementation of the OrderRepository port."""

    def __init__(self):
        self._data: dict[str, Order] = {}

    def add(self, order: Order) -> None:
        """Store an order in memory keyed by order id."""
        self._data[order.order_id] = order

    def get(self, order_id: str) -> Order | None:
        """Fetch an order by id from memory."""
        return self._data.get(order_id)