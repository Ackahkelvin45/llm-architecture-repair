"""Driven adapters for payment charging and customer notification."""

from core_entities import Order


class FakePaymentGateway:
    """A payment gateway stub that records charges instead of moving money."""

    def __init__(self) -> None:
        self.charges: list[tuple[str, int, str]] = []

    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        """Record a charge and return a synthetic payment reference."""
        self.charges.append((customer_id, amount_cents, currency))
        return f"pay-{len(self.charges):04d}"


class ConsoleNotifier:
    """A notifier that prints order confirmations to stdout."""

    def notify_order_placed(self, customer_id: str, order_id: str) -> None:
        """Print a short confirmation message."""
        print(f"Notification: order {order_id} placed for customer {customer_id}")


class FakeInventoryPort:
    """Placeholder inventory adapter kept for symmetry with other ports."""

    def stock_available(self, order: Order) -> bool:
        """Report that all quantities are available (always True here)."""
        return True