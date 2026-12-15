"""Presentation layer that renders order data as HTTP-style responses."""

import json


class OrderView:
    """Formats order results and errors into serialisable responses."""

    def render_order(self, order, status_code=201):
        """Render a single order as a JSON response dictionary."""
        return {
            "status_code": status_code,
            "content_type": "application/json",
            "body": json.dumps(order.to_dict()),
        }

    def render_orders(self, orders, status_code=200):
        """Render a collection of orders as a JSON response dictionary."""
        return {
            "status_code": status_code,
            "content_type": "application/json",
            "body": json.dumps([o.to_dict() for o in orders]),
        }

    def render_error(self, message, status_code=400):
        """Render an error message as a JSON response dictionary."""
        return {
            "status_code": status_code,
            "content_type": "application/json",
            "body": json.dumps({"error": message}),
        }