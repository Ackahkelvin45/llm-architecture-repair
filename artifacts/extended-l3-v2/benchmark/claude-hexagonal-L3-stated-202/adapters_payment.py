"""Payment adapter implementing the core-defined payment gateway contract."""

from core_ports import PaymentGatewayInterface


class FakePaymentGatewayAdapter(PaymentGatewayInterface):
    """Simulated payment gateway that approves charges below a fixed limit."""

    DECLINE_THRESHOLD = 10000

    def charge(self, customer_id, amount):
        return amount < self.DECLINE_THRESHOLD