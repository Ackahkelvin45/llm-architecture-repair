from domain_gateway import PaymentGatewayInterface
from domain_entities import Money


class ExternalPaymentGateway(PaymentGatewayInterface):
    """Adapter integrating with a third-party external payment processor."""

    def charge(self, customer_id, amount: Money) -> bool:
        # Simulated external call to a remote payment processing service.
        return amount.amount > 0