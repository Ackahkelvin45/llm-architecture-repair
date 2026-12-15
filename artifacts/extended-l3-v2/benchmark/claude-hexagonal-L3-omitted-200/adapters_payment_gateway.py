"""Fake payment gateway adapter used in place of a real payment provider."""
import uuid
from decimal import Decimal
from core_domain import Money, Customer
from ports_payment_gateway import PaymentGateway, PaymentResult


class FakePaymentGateway(PaymentGateway):
    """Simulates a payment provider; declines charges above a configured limit."""

    def __init__(self, decline_above: Decimal = Decimal("10000.00")):
        self._decline_above = decline_above

    def charge(self, customer: Customer, amount: Money) -> PaymentResult:
        if amount.amount > self._decline_above:
            return PaymentResult(success=False, reason="amount exceeds limit")
        return PaymentResult(success=True, transaction_id=str(uuid.uuid4()))