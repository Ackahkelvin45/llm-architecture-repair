class Order:
    """A purchase order that can be approved or rejected.

    properties: stateful
    """

    def __init__(self, order_id: str, customer: str, amount: float) -> None:
        self.order_id = order_id
        self.customer = customer
        self.amount = amount
        self._approved = False

    def approve(self) -> None:
        """Mark the order as approved."""
        self._approved = True

    def reject(self) -> None:
        """Mark the order as rejected."""
        self._approved = False

    @property
    def approved(self) -> bool:
        """Whether the order has been approved."""
        return self._approved


class InvalidOrderError(Exception):
    """Raised when an order is structurally invalid."""


class OrderRepositoryProtocol:
    """Core-defined persistence port implemented by outer layers.

    properties: stateful
    """

    def save(self, order: Order) -> None:
        """Persist an order."""

    def find(self, order_id: str) -> Order | None:
        """Retrieve an order by id, or None if absent."""


class OrderService:
    """Business logic governing order approval.

    properties: stateful
    """

    def __init__(self, repository: OrderRepositoryProtocol) -> None:
        self._repository = repository

    def approve(self, order_id: str) -> Order:
        """Approve a stored order, validating it first."""
        order = self._repository.find(order_id)
        if order is None:
            raise InvalidOrderError(f"Order {order_id} not found")
        if order.amount <= 0:
            raise InvalidOrderError("Order amount must be positive")
        order.approve()
        self._repository.save(order)
        return order