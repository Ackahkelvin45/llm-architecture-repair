from typing import Protocol, runtime_checkable


@runtime_checkable
class OrderUseCase(Protocol):
    """Inbound port describing the order approval use case."""

    def approve(self, order_id: str) -> object:
        """Approve the order identified by order_id."""