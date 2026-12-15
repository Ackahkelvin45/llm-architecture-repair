"""Core business logic for placing orders.

This service coordinates the domain entities and can only reach the
outside world through the ports it declares as dependencies. It knows
nothing about HTTP, databases, or any other concrete technology.
"""

from typing import List

from core_entity import Order
from ports_repository import OrderRepositoryPort
from ports_notifier import OrderNotifierPort


class OrderPlacementService:
    """Business service that places orders in the system.

    It validates incoming requests, builds the domain aggregate, persists
    it through the repository port, and announces the outcome through the
    notifier port.
    """

    def __init__(
        self,
        repository: OrderRepositoryPort,
        notifier: OrderNotifierPort,
    ) -> None:
        self._repository = repository
        self._notifier = notifier

    def place_order(self, reference: str, items: List[dict]) -> Order:
        """Create, persist and announce an order from raw input data.

        Raises ValueError if the request is malformed or no items are
        supplied.
        """
        if not reference:
            raise ValueError("Order reference is required")
        if not items:
            raise ValueError("An order must contain at least one item")

        order = Order(reference=reference)
        for item in items:
            order.add_line(sku=item["sku"], quantity=item["quantity"])

        saved = self._repository.save(order)
        self._notifier.order_placed(saved.reference, saved.total_quantity)
        return saved