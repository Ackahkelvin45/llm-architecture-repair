"""Presentation layer: HTTP-facing controller for the order placement feature.

This module belongs to the presentation ring of Clean Architecture. It
translates inbound requests into use-case calls and formats responses. It
knows nothing about persistence, frameworks, or business rules beyond the
shapes of the request/response DTOs it passes along.
"""

from __future__ import annotations

from typing import Any, Dict


class OrderController:
    """Handles incoming order requests and delegates to the application service.

    The controller is a thin adapter. It parses raw request data, invokes the
    ``OrderService``, and maps the resulting domain events to a plain response
    payload suitable for transport.
    """

    def __init__(self, order_service: Any) -> None:
        """Store the injected application service.

        Args:
            order_service: The application-layer service implementing the
                ``place_order`` use case. Injected so the presentation layer
                depends only on an abstraction at runtime.
        """
        self._order_service = order_service

    def post_order(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Accept a raw order request and return a transport-ready response.

        Args:
            request: A mapping containing ``customer_id`` and a list of
                ``items`` where each item has ``sku``, ``quantity``, and
                ``unit_price``.

        Returns:
            A mapping describing the outcome, including the created order id
            and total, or an error description.
        """
        try:
            result = self._order_service.place_order(
                customer_id=request["customer_id"],
                items=request["items"],
            )
        except KeyError as exc:
            return {"status": "error", "message": f"missing field: {exc.args[0]}"}
        except Exception as exc:  # pragma: no cover - defensive boundary
            return {"status": "error", "message": str(exc)}
        return {
            "status": "ok",
            "order_id": result["order_id"],
            "total": result["total"],
        }