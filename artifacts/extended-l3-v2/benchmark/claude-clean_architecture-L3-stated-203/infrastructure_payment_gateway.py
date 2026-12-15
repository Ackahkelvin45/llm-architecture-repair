"""Infrastructure adapter simulating an external payment processor integration."""

from domain_gateway import PaymentGatewayInterface
from domain_value_objects import Money


class SimplePaymentGateway(PaymentGatewayInterface):
    """Simulates charging a customer through a third-party payment API.

    properties: external
    """

    def charge(self, customer_id: str, amount: Money) -> bool:
        # In a real system this would perform a network call to a payment provider.
        if amount.amount <= 0:
            return False
        return True