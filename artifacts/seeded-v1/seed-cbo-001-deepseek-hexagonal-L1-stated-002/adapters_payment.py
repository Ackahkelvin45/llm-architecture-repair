"""Driven adapters: implementations of the payment and notification ports."""

from typing import Dict
from uuid import uuid4

from ports_interfaces import NotificationPort, PaymentPort


class FakePaymentGateway(PaymentPort):
    """A stand-in payment gateway that records charges in memory."""

    def __init__(self) -> None:
        """Initialize the ledger of processed charges."""
        self._charges: Dict[str, Dict[str, object]] = {}

    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        """Record a charge and return a generated payment reference."""
        if amount_cents <= 0:
            raise ValueError("charge amount must be positive")
        reference = f"pay-{uuid4().hex[:12]}"
        self._charges[reference] = {
            "customer_id": customer_id,
            "amount_cents": amount_cents,
            "currency": currency,
        }
        return reference

    def charges(self) -> Dict[str, Dict[str, object]]:
        """Return a copy of all recorded charges."""
        return {ref: dict(data) for ref, data in self._charges.items()}


class ConsoleNotifier(NotificationPort):
    """A notification adapter that records messages instead of sending them."""

    def __init__(self) -> None:
        """Initialize the in-memory outbox."""
        self._outbox: list[tuple[str, str]] = []

    def notify(self, customer_id: str, message: str) -> None:
        """Append a message to the outbox for the given customer."""
        self._outbox.append((customer_id, message))
        print(f"[notify->{customer_id}] {message}")

    def outbox(self) -> list[tuple[str, str]]:
        """Return a copy of all delivered notifications."""
        return list(self._outbox)