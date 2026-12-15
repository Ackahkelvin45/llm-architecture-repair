"""JSON-based view rendering of domain results."""

import json


class JsonView:
    """Renders domain results as JSON-formatted strings."""

    def render_user(self, user):
        return json.dumps({
            "user_id": user.user_id,
            "username": user.username,
            "email": user.email,
        })

    def render_order(self, order):
        payload = {
            "order_id": order.order_id,
            "user_id": order.user.user_id,
            "status": order.status,
            "items": [
                {
                    "product": item.product.name,
                    "quantity": item.quantity,
                    "subtotal": item.subtotal,
                }
                for item in order.items
            ],
            "total": order.total,
        }
        return json.dumps(payload)

    def render_orders(self, orders):
        return json.dumps([json.loads(self.render_order(o)) for o in orders])

    def render_error(self, message):
        return json.dumps({"error": message})