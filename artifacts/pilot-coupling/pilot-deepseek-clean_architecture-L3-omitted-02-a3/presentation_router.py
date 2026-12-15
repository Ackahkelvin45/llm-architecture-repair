"""Presentation layer: minimal routing table that maps paths to controller methods."""
from __future__ import annotations

from typing import Any, Callable, Dict, Tuple

from presentation_api import OrderApiController

Handler = Callable[[Dict[str, Any]], Dict[str, Any]]


class Router:
    """Dispatches simple (method, path-prefix) tuples to controller handlers."""

    def __init__(self, controller: OrderApiController) -> None:
        """Build the route table bound to the given controller."""
        self._controller = controller
        self._routes: Dict[Tuple[str, str], Handler] = {
            ("POST", "/orders"): lambda payload: controller.place_order(payload),
            ("GET", "/orders"): lambda payload: controller.get_order(payload["order_id"]),
            ("GET", "/customers"): lambda payload: controller.list_orders(payload["customer_id"]),
        }

    def dispatch(self, method: str, path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Resolve a request to a handler and invoke it."""
        handler = self._routes.get((method.upper(), path))
        if handler is None:
            return {"status": 404, "error": f"no route for {method} {path}"}
        return handler(payload)