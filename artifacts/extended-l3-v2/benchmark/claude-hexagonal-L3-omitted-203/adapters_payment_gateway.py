from ports_payment_gateway import PaymentGatewayPort
from core_exceptions import PaymentFailedError


class FakePaymentGatewayAdapter(PaymentGatewayPort):
    """Driven adapter simulating an external payment processor."""

    DECLINE_THRESHOLD = 10000

    def __init__(self):
        self._charged_transactions = []

    def charge(self, customer_id, amount):
        if amount > self.DECLINE_THRESHOLD:
            raise PaymentFailedError(
                f"Charge of {amount} for {customer_id} exceeds allowed limit."
            )
        transaction_id = f"TXN-{len(self._charged_transactions) + 1}"
        self._charged_transactions.append((transaction_id, customer_id, amount))
        return transaction_id