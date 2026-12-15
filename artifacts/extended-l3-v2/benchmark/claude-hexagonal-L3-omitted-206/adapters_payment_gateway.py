"""Fake payment gateway adapter implementing the payment port."""

from ports_payment import PaymentGatewayPort


class FakePaymentGatewayAdapter(PaymentGatewayPort):
    """Simulates an external payment processor for demo purposes.

    Charges succeed unless the amount exceeds a configured limit,
    mimicking a simple fraud/limit check performed by real gateways.
    """

    def __init__(self, max_allowed_amount: float = 10000.0):
        self._max_allowed_amount = max_allowed_amount
        self._charged_history = []

    def charge(self, customer_id: str, amount: float) -> bool:
        """Simulate charging a customer; fails if amount exceeds limit."""
        if amount <= 0:
            return False
        if amount > self._max_allowed_amount:
            return False
        self._charged_history.append((customer_id, amount))
        return True