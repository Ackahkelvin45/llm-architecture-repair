"""Presentation layer: response formatting helpers.

Maps use-case results and errors into transport-friendly mappings, keeping
the response contract in one place.
"""

from __future__ import annotations

from typing import Any, Dict


class OrderResponseFormatter:
    """Formats use-case outcomes into API-shaped response mappings."""

    def success(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Format a successful order placement result.

        Args:
            result: The mapping returned by the application service.

        Returns:
            A response mapping with status, id, and total.
        """
        return {
            "status": "ok",
            "order_id": result["order_id"],
            "total": result["total"],
        }

    def failure(self, message: str) -> Dict[str, Any]:
        """Format an error response.

        Args:
            message: A human-readable error description.

        Returns:
            A response mapping with status and message.
        """
        return {"status": "error", "message": message}