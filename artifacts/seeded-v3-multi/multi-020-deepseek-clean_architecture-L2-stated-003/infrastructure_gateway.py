"""
Infrastructure layer: payment gateway implementation.
Implements to the application outbound port.
properties: external
"""

from application_port import PaymentGateway


class StubPaymentGateway(PaymentGateway):
    """
    A deterministic payment gateway for development.
    properties: external
    """

    def charge(self, customer_id: str, amount_cents: int) -> bool:
        # Decline only non-positive amounts; accept everything else.
        return amount_cents > 0 and bool(customer_id)