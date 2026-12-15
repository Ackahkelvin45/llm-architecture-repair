from application_interfaces import PaymentGateway


class FakePaymentGateway(PaymentGateway):
    """A fake payment gateway implementation that approves charges below a configured limit."""

    def __init__(self, decline_above=10000.0):
        self._decline_above = decline_above

    def charge(self, customer_id, amount) -> bool:
        return amount <= self._decline_above