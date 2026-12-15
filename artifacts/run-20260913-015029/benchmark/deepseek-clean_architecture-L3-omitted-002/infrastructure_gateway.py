"""Infrastructure layer providing a simulated external payment gateway."""

from typing import List


class PaymentGateway:
    """Abstract payment gateway interface used by the application layer."""

    def charge(self, customer_id: str, amount: float) -> bool:
        """Charge the customer and report whether the payment succeeded."""
        raise NotImplementedError


class SimulatedPaymentGateway(PaymentGateway):
    """Deterministic gateway that approves charges below a credit limit."""

    def __init__(self, credit_limit: float = 1000.0) -> None:
        """Configure the gateway with a per-customer credit limit."""
        self._credit_limit = credit_limit
        self._charges: List[float] = []

    def charge(self, customer_id: str, amount: float) -> bool:
        """Approve the charge when it is within the configured credit limit."""
        approved = 0 < amount <= self._credit_limit
        if approved:
            self._charges.append(amount)
        return approved

    def total_charged(self) -> float:
        """Return the sum of all approved charges."""
        return sum(self._charges)