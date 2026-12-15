"""Concrete adapter integrating with an external payment processor."""

from domain_gateway import PaymentGatewayInterface
from domain_value_objects import Money


class SimplePaymentGateway(PaymentGatewayInterface):
    """Fake external payment processor adapter used for demonstration purposes."""

    def __init__(self):
        self._counter = 0

    def charge(self, customer_id: str, amount: Money) -> str:
        self._counter += 1
        return f"TXN-{customer_id}-{self._counter}-{amount.cents}"