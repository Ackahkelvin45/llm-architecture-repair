from domain_repository import OrderRepository, ProductRepository, CustomerRepository


class InMemoryOrderRepository(OrderRepository):
    """In-memory implementation of the OrderRepository port."""

    def __init__(self, store):
        self._store = store

    def save(self, order):
        self._store.orders[order.order_id] = order

    def get(self, order_id):
        return self._store.orders.get(order_id)

    def next_id(self):
        return self._store.generate_order_id()


class InMemoryProductRepository(ProductRepository):
    """In-memory implementation of the ProductRepository port."""

    def __init__(self, store):
        self._store = store

    def get(self, product_id):
        return self._store.products.get(product_id)

    def save(self, product):
        self._store.products[product.product_id] = product


class InMemoryCustomerRepository(CustomerRepository):
    """In-memory implementation of the CustomerRepository port."""

    def __init__(self, store):
        self._store = store

    def get(self, customer_id):
        return self._store.customers.get(customer_id)