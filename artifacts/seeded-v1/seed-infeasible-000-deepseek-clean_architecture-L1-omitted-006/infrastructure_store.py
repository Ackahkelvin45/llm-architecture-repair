"""Infrastructure layer: concrete in-memory persistence implementations."""

from domain_entity import Order, Product


class InMemoryProductCatalog:
    """A trivial in-memory catalogue of products.

    This class fulfils the persistence contract expected by the application
    layer without depending on any database driver.
    """

    def __init__(self) -> None:
        """Initialise an empty catalogue keyed by SKU."""
        self._products: dict[str, Product] = {}

    def add(self, product: Product) -> None:
        """Insert or replace a product in the catalogue."""
        self._products[product.sku] = product

    def find_by_sku(self, sku: str) -> Product | None:
        """Return the product for ``sku``, or ``None`` if absent."""
        return self._products.get(sku)

    def save(self, product: Product) -> None:
        """Persist the current state of ``product``."""
        self._products[product.sku] = product


class InMemoryOrderRepository:
    """A trivial in-memory repository for storing placed orders."""

    def __init__(self) -> None:
        """Initialise an empty order store keyed by order id."""
        self._orders: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Store or overwrite an order."""
        self._orders[order.order_id] = order

    def find_by_id(self, order_id: str) -> Order | None:
        """Return the order with ``order_id``, or ``None`` if absent."""
        return self._orders.get(order_id)

    def list_all(self) -> list[Order]:
        """Return all stored orders as a list."""
        return list(self._orders.values())