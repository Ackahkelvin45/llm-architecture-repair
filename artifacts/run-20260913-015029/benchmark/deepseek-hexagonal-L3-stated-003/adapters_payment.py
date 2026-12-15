"""Adapter layer: payment gateway implementation of a core-defined port."""

from core_order import PaymentGatewayPort


class FakePaymentGateway(PaymentGatewayPort):
    """A deterministic payment gateway for testing.

    properties: stateful
    """

    def __init__(self, limit_cents: int = 1_000_000) -> None:
        self.limit_cents = limit_cents
        self.charged_total_cents = 0

    def charge(self, customer_id: str, amount_cents: int) -> bool:
        """Approve the charge when within the configured limit."""
        if amount_cents <= 0 or amount_cents > self.limit_cents:
            return False
        self.charged_total_cents += amount_cents
        return True