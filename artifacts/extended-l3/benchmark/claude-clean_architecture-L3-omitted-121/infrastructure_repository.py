from domain_repository import OrderRepository, CustomerRepository


class InMemoryOrderRepository(OrderRepository):
    """In-memory implementation of the OrderRepository port, useful for testing/demo."""

    def __init__(self):
        self._store = {}

    def save(self, order):
        self._store[order.order_id] = order

    def get_by_id(self, order_id):
        return self._store.get(order_id)

    def list_by_customer(self, customer_id):
        return [o for o in self._store.values() if o.customer_id == customer_id]


class InMemoryCustomerRepository(CustomerRepository):
    """In-memory implementation of the CustomerRepository port, useful for testing/demo."""

    def __init__(self):
        self._store = {}

    def save(self, customer):
        self._store[customer.customer_id] = customer

    def get_by_id(self, customer_id):
        return self._store.get(customer_id)