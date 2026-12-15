from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class OrderStore(Protocol):
    """Outbound port describing order persistence."""

    def save(self, order: Any) -> None:
        """Persist the given order."""

    def find(self, order_id: str) -> Any:
        """Return the order for the given id, or None."""