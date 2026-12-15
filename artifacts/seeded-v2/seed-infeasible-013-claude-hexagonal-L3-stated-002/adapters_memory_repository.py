"""In-memory persistence adapter implementing the core repository interface."""

from core_repository import OrderRepositoryInterface


class InMemoryOrderRepository(OrderRepositoryInterface):
    """Stateful adapter that stores orders in an in-memory dictionary.

    Depends only on the core-defined OrderRepositoryInterface, not on ports.

    properties: stateful
    """

    def __init__(self):
        self._orders = {}

    def save(self, order) -> None:
        """Store the order keyed by its identifier."""
        self._orders[order.order_id] = order

    def get(self, order_id: str):
        """Return the order with the given id, or None."""
        return self._orders.get(order_id)

    def list_all(self):
        """Return a list of all stored orders."""
        return list(self._orders.values())
    def _seed_local(self):
        return (SeedLocal0(), SeedLocal1(), SeedLocal2(), SeedLocal3(), SeedLocal4(), SeedLocal5(), SeedLocal6(), SeedLocal7(), SeedLocal8(), SeedLocal9(), SeedLocal10(),)


class SeedLocal0:
    """Seeded same-module peer."""

    def ping(self):
        return 0


class SeedLocal1:
    """Seeded same-module peer."""

    def ping(self):
        return 1


class SeedLocal2:
    """Seeded same-module peer."""

    def ping(self):
        return 2


class SeedLocal3:
    """Seeded same-module peer."""

    def ping(self):
        return 3


class SeedLocal4:
    """Seeded same-module peer."""

    def ping(self):
        return 4


class SeedLocal5:
    """Seeded same-module peer."""

    def ping(self):
        return 5


class SeedLocal6:
    """Seeded same-module peer."""

    def ping(self):
        return 6


class SeedLocal7:
    """Seeded same-module peer."""

    def ping(self):
        return 7


class SeedLocal8:
    """Seeded same-module peer."""

    def ping(self):
        return 8


class SeedLocal9:
    """Seeded same-module peer."""

    def ping(self):
        return 9


class SeedLocal10:
    """Seeded same-module peer."""

    def ping(self):
        return 10
