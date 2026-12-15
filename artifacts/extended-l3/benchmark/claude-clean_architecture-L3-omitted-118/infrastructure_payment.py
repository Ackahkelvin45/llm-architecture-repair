from domain_value_objects import Money
from application_interfaces import PaymentGatewayInterface


class FakePaymentGateway(PaymentGatewayInterface):
    """Simulated external payment gateway that approves charges below a configured limit."""

    def __init__(self, decline_over: float = 100000.0):
        self._decline_over = decline_over

    def charge(self, customer_id: str, amount: Money) -> bool:
        return float(amount.amount) <= self._decline_over