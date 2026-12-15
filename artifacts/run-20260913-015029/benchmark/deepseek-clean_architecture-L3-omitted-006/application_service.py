"""Application layer: use cases orchestrating domain and infrastructure.

The service depends on abstractions (ports) declared here, not on concrete
infrastructure details.
"""

import uuid
from typing import Optional, Protocol

from domain_entity import Order, DomainError


class OrderRepository(Protocol):
    """Port describing persistence operations the application requires."""

    def save(self, order: Order) -> None:
        """Persist an order."""
        ...

    def get(self, order_id: str) -> Optional[Order]:
        """Retrieve an order by id, or None when absent."""
        ...


class InventoryGateway(Protocol):
    """Port describing stock operations the application requires."""

    def has_stock(self, sku: str, quantity: int) -> bool:
        """Report whether the requested quantity is available."""
        ...

    def reserve(self, sku: str, quantity: int) -> None:
        """Reserve stock for an order."""
        ...


class OrderApplicationService:
    """Use-case service holding the business logic for placing orders."""

    def __init__(
        self,
        order_repository: OrderRepository,
        inventory_gateway: InventoryGateway,
    ) -> None:
        """Store the injected ports used by the use cases."""
        self._orders = order_repository
        self._inventory = inventory_gateway

    def place_order(self, customer_id: str, sku: str, quantity: int) -> Order:
        """Place an order after validating input and reserving stock."""
        if not customer_id:
            raise DomainError("customer_id is required")
        if quantity <= 0:
            raise DomainError("quantity must be positive")
        if not self._inventory.has_stock(sku, quantity):
            raise DomainError(f"insufficient stock for sku {sku}")

        self._inventory.reserve(sku, quantity)
        order = Order(
            order_id=str(uuid.uuid4()),
            customer_id=customer_id,
            sku=sku,
            quantity=quantity,
        )
        self._orders.save(order)
        return order

    def get_order(self, order_id: str) -> Optional[Order]:
        """Return an order by id, or None when it does not exist."""
        return self._orders.get(order_id)