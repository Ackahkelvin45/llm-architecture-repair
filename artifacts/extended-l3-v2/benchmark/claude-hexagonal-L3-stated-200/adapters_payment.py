"""Driven adapter simulating a payment gateway integration."""

from core_interfaces import PaymentGatewayInterface


class SimulatedPaymentGateway(PaymentGatewayInterface):
    """Approves any positive charge amount to emulate a payment provider.

    properties: stateless
    """

    def charge(self, customer_id, amount):
        return amount > 0