"""Infrastructure adapters for payment processing and id generation."""

import itertools
from application_interfaces import PaymentGateway, OrderIdGenerator


class FakePaymentGateway(PaymentGateway):
    """Simulated payment gateway that declines charges above a configured limit."""

    def __init__(self, decline_above: float = 10000.0):
        self._decline_above = decline_above

    def charge(self, customer_id: str, amount: float, currency: str) -> bool:
        """Return True unless the amount exceeds the configured decline threshold."""
        return amount <= self._decline_above


class SequentialOrderIdGenerator(OrderIdGenerator):
    """Generates simple sequential order identifiers, e.g. order-1, order-2."""

    def __init__(self):
        self._counter = itertools.count(1)

    def next_id(self) -> str:
        return f"order-{next(self._counter)}"