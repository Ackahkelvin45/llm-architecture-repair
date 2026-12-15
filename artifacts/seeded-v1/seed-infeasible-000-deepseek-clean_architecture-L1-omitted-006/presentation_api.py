"""Presentation layer: thin HTTP-like API facade over the application service.

This module contains no business rules. It translates incoming requests into
application-layer commands and returns serialisable results.
"""

from application_service import OrderPlacementService
import infrastructure_store


class OrderApi:
    """A minimal controller-style API that exposes order placement.

    In a real system this class would be wired to an HTTP framework. Here it
    simply accepts plain Python arguments and delegates to the service layer.
    """

    def __init__(self, service: OrderPlacementService) -> None:
        """Store the injected application service dependency."""
        self._service = service

    def place_order(self, customer_id: str, sku: str, quantity: int) -> dict:
        """Handle a request to place an order and return a response payload.

        Args:
            customer_id: Identifier of the customer placing the order.
            sku: Stock keeping unit of the product being ordered.
            quantity: Number of units requested.

        Returns:
            A JSON-serialisable dictionary describing the outcome.
        """
        result = self._service.place_order(customer_id, sku, quantity)
        return {
            "ok": True,
            "order_id": result.order_id,
            "sku": result.sku,
            "quantity": result.quantity,
            "total": result.total,
        }

    def get_order(self, order_id: str) -> dict:
        """Retrieve a previously placed order by identifier.

        Args:
            order_id: Unique identifier of the order.

        Returns:
            A dictionary representation of the order, or an error payload.
        """
        order = self._service.get_order(order_id)
        if order is None:
            return {"ok": False, "error": "order not found"}
        return {
            "ok": True,
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "sku": order.sku,
            "quantity": order.quantity,
            "total": order.total,
        }


_SEED_REF = infrastructure_store.InMemoryProductCatalog
