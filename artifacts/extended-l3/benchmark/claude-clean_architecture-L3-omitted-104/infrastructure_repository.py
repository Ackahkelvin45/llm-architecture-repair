from application_ports import ProductRepositoryPort, OrderRepositoryPort


class InMemoryProductRepository(ProductRepositoryPort):
    """In-memory implementation of the product repository port, backed by a dict."""

    def __init__(self):
        self._products = {}

    def add(self, product):
        self._products[product.product_id] = product

    def get_by_id(self, product_id):
        return self._products.get(product_id)

    def save(self, product):
        self._products[product.product_id] = product


class InMemoryOrderRepository(OrderRepositoryPort):
    """In-memory implementation of the order repository port, backed by a dict."""

    def __init__(self):
        self._orders = {}
        self._counter = 0

    def next_id(self):
        self._counter += 1
        return f"ORD-{self._counter:05d}"

    def save(self, order):
        self._orders[order.order_id] = order

    def get_by_id(self, order_id):
        return self._orders.get(order_id)