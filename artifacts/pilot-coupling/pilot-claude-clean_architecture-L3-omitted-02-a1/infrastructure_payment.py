"""Infrastructure adapter simulating an external payment gateway."""

import uuid

from application_interfaces import PaymentGateway
from domain_value_objects import Money


class SimulatedPaymentGateway(PaymentGateway):
    """A fake payment processor that always succeeds and returns a fake id.

    In a real system this class would call out to a payment provider's API;
    here it stands in as a concrete adapter fulfilling the application port.
    """

    def __init__(self, decline_over_cents: int = None):
        # optional rule useful for testing failure paths
        self._decline_over_cents = decline_over_cents

    def charge(self, customer_id: str, amount: Money) -> str:
        if self._decline_over_cents is not None and amount.amount_cents > self._decline_over_cents:
            raise RuntimeError(f"Payment declined for customer '{customer_id}': amount too high")
        return f"txn_{uuid.uuid4().hex[:12]}"