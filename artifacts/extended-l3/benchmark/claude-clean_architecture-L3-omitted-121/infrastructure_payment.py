from application_ports import PaymentGateway


class SimplePaymentGateway(PaymentGateway):
    """Simulated payment gateway implementation that always approves charges."""

    def __init__(self):
        self._charges = []

    def charge(self, customer_id, amount):
        self._charges.append((customer_id, amount))
        return True