from application_ports import PaymentGatewayPort
from domain_value_objects import Money


class FakePaymentGateway(PaymentGatewayPort):
    """A fake payment gateway that approves charges below a configured limit."""

    def __init__(self, decline_over_amount: float = 100000.0):
        self._decline_over_amount = decline_over_amount

    def charge(self, customer_id: str, amount: Money) -> bool:
        if amount.amount > self._decline_over_amount:
            return False
        return True