"""Controller layer exposing order operations as request handlers."""
from controller_seedpeers import SeedPeerController0, SeedPeerController1, SeedPeerController2
from model_seedpeers import SeedPeerModel0, SeedPeerModel1, SeedPeerModel2, SeedPeerModel3, SeedPeerModel4, SeedPeerModel5
from view_seedpeers import SeedPeerView0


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
    def _seed_couplings(self, p0: SeedPeerController0, p1: SeedPeerController1, p2: SeedPeerController2, p3: SeedPeerModel0, p4: SeedPeerModel1, p5: SeedPeerModel2, p6: SeedPeerModel3, p7: SeedPeerModel4, p8: SeedPeerModel5, p9: SeedPeerView0):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)
