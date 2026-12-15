"""Driven adapters for payment and notification external systems."""

from ports_repository import PaymentGatewayPort, NotificationPort


class FakePaymentGateway(PaymentGatewayPort):
    """A deterministic in-process stand-in for a real payment provider."""

    def __init__(self, always_succeed: bool = True) -> None:
        self._always_succeed = always_succeed
        self.charged: list = []

    def charge(self, customer_id: str, amount_cents: int) -> bool:
        """Record the charge and report success according to configuration."""
        self.charged.append((customer_id, amount_cents))
        return self._always_succeed


class ConsoleNotifier(NotificationPort):
    """Prints notifications to standard output."""

    def __init__(self) -> None:
        self.messages: list = []

    def notify(self, customer_id: str, message: str) -> None:
        """Record and print a notification message."""
        self.messages.append((customer_id, message))
        print(f"[notify] {customer_id}: {message}")