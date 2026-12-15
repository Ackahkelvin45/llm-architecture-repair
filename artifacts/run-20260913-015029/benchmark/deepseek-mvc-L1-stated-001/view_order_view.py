"""Presentation helpers that render order data for the API layer.

This module deliberately imports nothing from the model layer; it operates
only on the plain dictionaries handed to it by the controller.
"""

import json
from typing import Dict, List


class OrderView:
    """Serialises order payloads into JSON-shaped structures for clients."""

    def render_order(self, order_data: Dict) -> Dict:
        """Convert a plain order dict into a public response payload."""
        return {
            "order_id": order_data["order_id"],
            "customer_id": order_data["customer_id"],
            "status": order_data["status"],
            "total": order_data["total"],
            "lines": [
                {
                    "product_id": line["product_id"],
                    "quantity": line["quantity"],
                    "unit_price": line["unit_price"],
                }
                for line in order_data["lines"]
            ],
        }

    def render_error(self, message: str, status_code: int = 400) -> Dict:
        """Render a standard error envelope."""
        return {"error": message, "status_code": status_code}

    def to_json(self, payload: Dict) -> str:
        """Serialise a payload dict to a JSON string."""
        return json.dumps(payload)

    def render_list(self, orders: List[Dict]) -> Dict:
        """Render a collection of order payloads."""
        return {"orders": [self.render_order(o) for o in orders]}