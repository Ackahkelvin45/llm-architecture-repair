"""Driven adapter implementing PaymentPort with a fake payment gateway."""

import random

from ports_payment import PaymentPort


class FakePaymentGateway(PaymentPort):
    """A configurable fake payment gateway used for demos and tests."""

    def __init__(self, always_approve: bool = True):
        self._always_approve = always_approve

    def charge(self, order) -> bool:
        """Approve the charge deterministically or probabilistically."""
        if self._always_approve:
            return True
        return random.random() > 0.1

    def refund(self, order) -> bool:
        """Always succeed when refunding in this fake implementation."""
        return True