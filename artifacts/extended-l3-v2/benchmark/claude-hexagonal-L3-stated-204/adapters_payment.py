"""Adapter implementing the payment gateway port with simulated behaviour."""

import uuid

from ports_payment import PaymentGateway
from core_exceptions import PaymentDeclinedError


class SimplePaymentGateway(PaymentGateway):
    """
    Simulated payment gateway adapter used for demonstration purposes.
    """

    def charge(self, order_id: str, amount: float) -> str:
        if amount <= 0:
            raise PaymentDeclinedError("Charge amount must be positive")
        return str(uuid.uuid4())

    def refund(self, transaction_id: str) -> None:
        return None