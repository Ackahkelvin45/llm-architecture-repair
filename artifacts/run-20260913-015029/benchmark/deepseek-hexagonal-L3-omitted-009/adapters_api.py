"""Driving adapter exposing the core over a simple request/response API.

This adapter translates external calls into core service invocations and
transforms domain exceptions into caller friendly error payloads.
"""

from typing import Dict, List

from core_service import OrderPlacementService


class OrderApiAdapter:
    """Driving adapter that presents order placement as a JSON-like API.

    It depends only on the application service and handles the boundary
    concerns of translating input and catching expected errors.
    """

    def __init__(self, service: OrderPlacementService) -> None:
        self._service = service

    def post_orders(self, payload: Dict) -> Dict:
        """Handle an order placement request.

        Returns a response dictionary containing either the created order
        reference or an error message.
        """
        reference = payload.get("reference", "")
        items: List[Dict] = payload.get("items", [])
        try:
            order = self._service.place_order(reference, items)
        except (ValueError, KeyError) as error:
            return {"status": 400, "error": str(error)}
        return {
            "status": 201,
            "reference": order.reference,
            "total_quantity": order.total_quantity,
        }