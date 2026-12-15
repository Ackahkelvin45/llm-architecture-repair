"""Domain payment gateway interface module."""

from domain_value_objects import Money


class PaymentGateway:
    """Abstract gateway interface used by domain services to authorize payments
    with an external payment processor.

    properties: external
    """

    def charge(self, customer_id, amount: Money) -> bool:
        raise NotImplementedError