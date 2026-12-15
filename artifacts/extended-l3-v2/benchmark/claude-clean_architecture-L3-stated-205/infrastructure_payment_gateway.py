from domain_gateway import PaymentGatewayPort


class SimulatedExternalPaymentGateway(PaymentGatewayPort):
    """Adapter simulating a call to an external third-party payment provider.

    properties: external
    """

    def __init__(self, decline_threshold=1000):
        self._decline_threshold = decline_threshold

    def charge(self, customer_id, amount):
        return amount.amount <= self._decline_threshold