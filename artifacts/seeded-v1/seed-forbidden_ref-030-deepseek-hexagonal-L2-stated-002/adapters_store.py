"""In-memory adapter implementations of the persistence and catalog ports.

properties: stateful
"""


class InMemoryCatalogAdapter:
    """Adapter providing catalog lookups from a dict of products.

    properties: stateful
    """

    def __init__(self, products) -> None:
        self._products = {p.sku: p for p in products}

    def find_product(self, sku: str):
        return self._products.get(sku)


class InMemoryInventoryAdapter:
    """Adapter tracking available stock in memory.

    properties: stateful
    """

    def __init__(self, stock):
        self._stock = dict(stock)

    def reserve(self, sku: str, quantity: int) -> None:
        if self._stock.get(sku, 0) < quantity:
            raise LookupError(f"insufficient stock for {sku}")
        self._stock[sku] -= quantity

    def available(self, sku: str) -> int:
        return self._stock.get(sku, 0)


class InMemoryOrderRepositoryAdapter:
    """Adapter persisting orders in a process-local dict.

    properties: stateful
    """

    def __init__(self) -> None:
        self._orders = {}

    def save(self, order) -> None:
        self._orders[order.order_id] = order

    def get(self, order_id: str):
        return self._orders.get(order_id)