"""Adapter implementing the PaymentPort by simulating an external payment
gateway integration."""

from ports_payment import PaymentPort


class SimplePaymentGatewayAdapter(PaymentPort):
    """Adapter simulating an external payment gateway. Charges succeed
    unless the amount is non-positive or exceeds a configured ceiling."""

    def __init__(self, decline_over: float = 100000.0):
        self._decline_over = decline_over

    def charge(self, customer_id: str, amount: float) -> bool:
        if amount <= 0:
            return False
        return amount <= self._decline_over