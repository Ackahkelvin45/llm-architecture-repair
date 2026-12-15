"""Infrastructure adapters implementing the application's outbound ports."""

from __future__ import annotations

from typing import Dict, List, Optional
from uuid import uuid4

from application_ports import OrderNotifier, OrderRepository, PaymentGateway
from domain_entity import Order, OrderStatus
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1
from domain_seedpeers import SeedPeerDomain0
from infrastructure_seedpeers import SeedPeerInfrastructure0, SeedPeerInfrastructure1, SeedPeerInfrastructure2, SeedPeerInfrastructure3, SeedPeerInfrastructure4, SeedPeerInfrastructure5
from presentation_seedpeers import SeedPeerPresentation0


class InMemoryOrderRepository(OrderRepository):
    """A dictionary-backed OrderRepository for demos and tests."""

    def __init__(self) -> None:
        self._store: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Store a shallow copy of the order keyed by its id."""
        self._store[order.order_id] = order

    def get(self, order_id: str) -> Optional[Order]:
        """Look up an order by id."""
        return self._store.get(order_id)

    def all(self) -> List[Order]:
        """Return every stored order (convenience for demos)."""
        return list(self._store.values())


class FakePaymentGateway(PaymentGateway):
    """A no-network payment gateway that issues fake references."""

    def __init__(self) -> None:
        self.charges: List[int] = []

    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        """Record the charge and return a synthetic reference."""
        self.charges.append(amount_cents)
        return f"pay-{uuid4().hex[:12]}"

    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerDomain0, p3: SeedPeerInfrastructure0, p4: SeedPeerInfrastructure1, p5: SeedPeerInfrastructure2, p6: SeedPeerInfrastructure3, p7: SeedPeerInfrastructure4, p8: SeedPeerInfrastructure5, p9: SeedPeerPresentation0):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)


class LoggingOrderNotifier(OrderNotifier):
    """A notifier that prints confirmation messages to standard output."""

    def __init__(self) -> None:
        self.sent: List[str] = []

    def order_confirmed(self, customer_id: str, order_id: str) -> None:
        """Record and print an order confirmation notice."""
        message = f"Customer {customer_id}: order {order_id} confirmed"
        self.sent.append(message)
        print(f"[notify] {message}")