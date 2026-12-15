"""Infrastructure implementation of the PaymentGateway port."""

from decimal import Decimal

from application_interfaces import PaymentGateway


class SimplePaymentGateway(PaymentGateway):
    """Simulates a payment provider that approves any positive charge.

    A real implementation would call out to an external payment API
    (e.g. Stripe, Adyen) using network I/O.
    """

    def charge(self, customer_id: str, amount: Decimal, currency: str) -> bool:
        if amount <= 0:
            return False
        # Simulated successful charge for demo purposes.
        return True