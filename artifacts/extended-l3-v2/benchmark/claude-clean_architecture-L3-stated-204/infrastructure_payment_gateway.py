"""Infrastructure module providing a simulated external payment gateway."""

from domain_payment_gateway import PaymentGateway
from domain_value_objects import Money


class ExternalPaymentGateway(PaymentGateway):
    """Concrete integration with a simulated external payment processor.

    properties: external
    """

    def charge(self, customer_id, amount: Money) -> bool:
        # Simulated external call; in a real system this would perform
        # network I/O against a third-party payment processor.
        return amount.amount >= 0