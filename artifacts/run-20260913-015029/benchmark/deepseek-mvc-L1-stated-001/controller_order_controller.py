"""HTTP-style controller that mediates between the view and the model."""

from typing import Dict

from model_order_service import OrderService
from view_order_view import OrderView


class OrderController:
    """Translates incoming requests into service calls and renders responses."""

    def __init__(self, service: OrderService, view: OrderView) -> None:
        self._service = service
        self._view = view

    @staticmethod
    def _to_dict(order) -> Dict:
        """Flatten an Order aggregate into a plain dictionary for the view."""
        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "status": order.status,
            "total": order.total(),
            "lines": [
                {
                    "product_id": line.product_id,
                    "quantity": line.quantity,
                    "unit_price": line.unit_price,
                }
                for line in order.lines
            ],
        }

    def create_order(self, request: Dict) -> Dict:
        """Handle a request to place a new order."""
        try:
            order = self._service.place_order(
                customer_id=request.get("customer_id", ""),
                items=request.get("items", []),
            )
        except (ValueError, KeyError) as exc:
            return self._view.render_error(str(exc), 400)

        return self._view.render_order(self._to_dict(order))

    def get_order(self, request: Dict) -> Dict:
        """Handle a request to retrieve an existing order."""
        try:
            order = self._service.get_order(request.get("order_id", ""))
        except KeyError as exc:
            return self._view.render_error(str(exc), 404)

        return self._view.render_order(self._to_dict(order))