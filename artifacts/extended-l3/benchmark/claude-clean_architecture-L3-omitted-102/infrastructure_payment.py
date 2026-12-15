"""Infrastructure adapter implementing the PaymentGatewayPort.

Simulates an external payment processor without any third-party
dependency, using a simple business rule to decide success/failure.
"""

from application_interfaces import PaymentGatewayPort
from domain_value_objects import Money


class SimplePaymentGateway(PaymentGatewayPort):
    """A fake payment gateway used for demos and tests.

    Charges succeed unless the amount exceeds a configured limit,
    simulating a declined transaction for very large orders.
    """

    def __init__(self, decline_above: Money = None):
        self._decline_above = decline_above or Money(10000, "USD")

    def charge(self, customer_id, amount: Money) -> bool:
        if amount.currency != self._decline_above.currency:
            # Different currency demo orders are always approved here.
            return True
        return not amount.is_greater_than(self._decline_above)