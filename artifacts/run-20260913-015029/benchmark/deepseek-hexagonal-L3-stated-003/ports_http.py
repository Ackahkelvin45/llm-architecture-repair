"""Port layer: transport-neutral request/response contracts."""

from core_order import Order


class OrderRequest:
    """Validated request data for placing an order.

    properties: immutable
    """

    def __init__(self, customer_id: str, items: list[tuple[str, int, int]]) -> None:
        self.customer_id = customer_id
        self.items = items


class OrderResponse:
    """Response data describing a placed order.

    properties: immutable
    """

    def __init__(self, order_id: str, total_cents: int, placed: bool) -> None:
        self.order_id = order_id
        self.total_cents = total_cents
        self.placed = placed


class OrderPresenterPort:
    """Interface for rendering an order into a response.

    properties: interface
    """

    def present(self, order: Order) -> OrderResponse:
        """Convert an order into a response object."""
        raise NotImplementedError