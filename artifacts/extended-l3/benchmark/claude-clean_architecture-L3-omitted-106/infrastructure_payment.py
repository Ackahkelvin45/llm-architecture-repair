from application_interfaces import PaymentGateway


class SimulatedPaymentGateway(PaymentGateway):
    """Payment adapter that simulates charging a customer without any real transaction."""

    def __init__(self):
        self._ledger = []

    def charge(self, customer, amount):
        self._ledger.append((customer.customer_id, amount.amount, amount.currency))
        print(f"[payment] Charged {amount.amount} {amount.currency} to {customer.name}")
        return True