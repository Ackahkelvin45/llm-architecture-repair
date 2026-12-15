"""Infrastructure layer: in-memory persistence adapter for orders.

Implements the repository port used by the application layer. This
module may import the domain but must not import the presentation or
application layers.
"""

from typing import Dict, Optional

from domain_entity import Order


class OrderRepository:
    """A simple in-memory store for Order aggregates.

    Acts as the persistence port: the application layer depends on this
    interface, while concrete storage details live here.
    """

    def __init__(self) -> None:
        """Initialise the empty backing dictionary."""
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Persist (or overwrite) the given order."""
        self._orders[order.order_id] = order

    def find_by_id(self, order_id: str) -> Optional[Order]:
        """Return the stored order for the given id, or None."""
        return self._orders.get(order_id)

    def list_all(self) -> list:
        """Return every stored order."""
        return list(self._orders.values())