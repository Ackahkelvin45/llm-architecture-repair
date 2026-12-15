"""Application service holding the order placement business logic."""

from typing import List
from uuid import uuid4

from core_models import Order, OrderLine
from ports_interfaces import (
    ProductCatalogPort,
    OrderRepositoryPort,
    OrderPlacementPort,
)


class OrderService(OrderPlacementPort):
    """Coordinates order placement across catalog and repository ports."""

    def __init__(
        self,
        catalog: ProductCatalogPort,
        repository: OrderRepositoryPort,
    ) -> None:
        self._catalog = catalog
        self._repository = repository

    def place_order(self, customer_id: str, items: List[dict]) -> str:
        """Build, validate and persist an order from raw line items."""
        if not items:
            raise ValueError("An order requires at least one item")

        order = Order(order_id=str(uuid4()), customer_id=customer_id)
        for item in items:
            product = self._catalog.find_product(item["product_id"])
            order.add_line(OrderLine(product, int(item["quantity"])))

        order.confirm()
        self._repository.save(order)
        return order.order_id