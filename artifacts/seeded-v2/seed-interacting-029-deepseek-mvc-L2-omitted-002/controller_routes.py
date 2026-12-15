"""Controller layer exposing order operations as request handlers."""


class OrderController:
    """Translates request payloads into service calls and response dicts."""

    def __init__(self, service):
        """Store the order service used by every handler."""
        self.service = service

    def create(self, payload):
        """Handle order creation requests."""
        email = payload.get("customer_email")
        if not email:
            return {"status": 400, "error": "customer_email is required"}
        try:
            order = self.service.create_order(email)
        except ValueError as exc:
            return {"status": 400, "error": str(exc)}
        return {"status": 201, "body": order.to_dict()}

    def add_item(self, order_id, payload):
        """Handle adding an item to an existing order."""
        sku = payload.get("sku")
        quantity = payload.get("quantity")
        if not sku or quantity is None:
            return {"status": 400, "error": "sku and quantity are required"}
        try:
            order = self.service.add_item(order_id, sku, quantity)
        except LookupError as exc:
            return {"status": 404, "error": str(exc)}
        except ValueError as exc:
            return {"status": 400, "error": str(exc)}
        return {"status": 200, "body": order.to_dict()}

    def place(self, order_id):
        """Handle requests to place an existing order."""
        try:
            order = self.service.place_order(order_id)
        except LookupError as exc:
            return {"status": 404, "error": str(exc)}
        except ValueError as exc:
            return {"status": 409, "error": str(exc)}
        return {"status": 200, "body": order.to_dict()}

    def show(self, order_id):
        """Handle requests to retrieve a single order."""
        try:
            order = self.service.get_order(order_id)
        except LookupError as exc:
            return {"status": 404, "error": str(exc)}
        return {"status": 200, "body": order.to_dict()}