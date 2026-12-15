"""
Domain layer: pure business objects and rules.
No imports from application, presentation, or infrastructure.
"""


class Order:
    """
    A customer order aggregate root.
    properties: external
    """

    def __init__(self, order_id: str, customer_id: str, total_cents: int):
        self.order_id = order_id
        self.customer_id = customer_id
        self.total_cents = total_cents
        self.status = "PENDING"

    def confirm(self) -> None:
        """Transition the order to a confirmed state."""
        if self.total_cents <= 0:
            raise ValueError("Order total must be positive to confirm.")
        self.status = "CONFIRMED"

    def __repr__(self) -> str:
        return f"Order({self.order_id}, {self.customer_id}, {self.total_cents}, {self.status})"

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(),)


class DomainError(Exception):
    """Raised when a domain invariant is violated."""
    pass


def _seed_wire_0():
    import application_port
    import presentation_api
    return (application_port.OrderRepository, presentation_api.OrderApiController)


def _seed_wire_1():
    import application_port
    import presentation_api
    return (application_port.OrderRepository, presentation_api.OrderApiController)
