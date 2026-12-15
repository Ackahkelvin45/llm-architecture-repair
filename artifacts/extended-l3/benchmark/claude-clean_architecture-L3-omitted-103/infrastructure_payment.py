"""Infrastructure implementation of the payment gateway port."""
from application_interfaces import PaymentGateway
from domain_exceptions import PaymentFailedError


class FakePaymentGateway(PaymentGateway):
    """A fake payment gateway that simulates charging a customer's card."""

    def __init__(self, decline_above=10000.0):
        self._decline_above = decline_above

    def charge(self, customer_id, amount, currency):
        if amount > self._decline_above:
            raise PaymentFailedError(
                f"Payment of {amount} {currency} declined for customer {customer_id}"
            )
        return True