"""Application layer: use-case orchestration and business logic."""

from dataclasses import dataclass

from domain_entity import Order, Product
from infrastructure_store import InMemoryOrderRepository, InMemoryProductCatalog


@dataclass(frozen=True)
class OrderResult:
    """Outcome of a successfully placed order."""

    order_id: str
    sku: str
    quantity: int
    total: float


class OrderPlacementService:
    """Application service implementing the 'place order' use case.

    The service enforces business rules (stock availability, positive
    quantities) and coordinates domain entities with infrastructure
    repositories. It depends only on abstractions from the domain and
    infrastructure layers.
    """

    def __init__(
        self,
        orders: InMemoryOrderRepository,
        catalog: InMemoryProductCatalog,
    ) -> None:
        """Inject the order repository and product catalog dependencies."""
        self._orders = orders
        self._catalog = catalog

    def place_order(self, customer_id: str, sku: str, quantity: int) -> OrderResult:
        """Validate, price, persist and return a new order.

        Args:
            customer_id: Identifier of the purchasing customer.
            sku: Product identifier to purchase.
            quantity: Number of units to purchase.

        Returns:
            An ``OrderResult`` describing the persisted order.

        Raises:
            ValueError: If the quantity is not positive.
            LookupError: If the product does not exist.
            RuntimeError: If there is insufficient stock.
        """
        if quantity <= 0:
            raise ValueError("quantity must be positive")

        product: Product | None = self._catalog.find_by_sku(sku)
        if product is None:
            raise LookupError(f"unknown product: {sku}")

        if product.stock < quantity:
            raise RuntimeError(f"insufficient stock for {sku}")

        total = product.price * quantity
        order = Order.create(
            customer_id=customer_id,
            sku=sku,
            quantity=quantity,
            total=total,
        )

        product.reduce_stock(quantity)
        self._catalog.save(product)
        self._orders.save(order)

        return OrderResult(
            order_id=order.order_id,
            sku=order.sku,
            quantity=order.quantity,
            total=order.total,
        )

    def get_order(self, order_id: str) -> Order | None:
        """Look up a stored order by its identifier.

        Args:
            order_id: Unique identifier of the order.

        Returns:
            The matching ``Order`` or ``None`` if it does not exist.
        """
        return self._orders.find_by_id(order_id)