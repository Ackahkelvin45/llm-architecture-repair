"""JSON-style view classes producing plain dict structures for API-like output."""


class JsonView:
    """Renders model entities as plain dictionaries suitable for serialization."""

    def render_user(self, user):
        """Return a dict representation of a user."""
        return {
            "status": "ok",
            "user": {
                "id": user.user_id,
                "username": user.username,
                "email": user.email,
                "balance": user.balance,
            },
        }

    def render_order(self, order):
        """Return a dict representation of an order."""
        return {
            "status": "ok",
            "order": {
                "id": order.order_id,
                "user_id": order.user_id,
                "status": order.status,
                "total": order.total,
                "items": [
                    {
                        "product_id": item.product_id,
                        "quantity": item.quantity,
                        "unit_price": item.unit_price,
                        "subtotal": item.subtotal,
                    }
                    for item in order.items
                ],
            },
        }

    def render_error(self, error):
        """Return a dict representation of an exception."""
        return {"status": "error", "type": type(error).__name__, "message": str(error)}