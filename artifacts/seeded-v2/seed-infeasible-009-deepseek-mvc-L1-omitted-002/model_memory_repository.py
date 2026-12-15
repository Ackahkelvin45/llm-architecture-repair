"""In-memory adapter implementing the storage port."""

from typing import Optional

from model_entities import Customer, ShortLink
from model_repository import LinkRepository


class InMemoryLinkRepository(LinkRepository):
    """Keeps customers and links in plain dictionaries for local runs and tests."""

    def __init__(self) -> None:
        """Create empty stores for customers and links."""
        self._customers: dict[str, Customer] = {}
        self._links: dict[str, ShortLink] = {}

    def save_customer(self, customer: Customer) -> None:
        """Store a customer, replacing any existing entry with the same id."""
        self._customers[customer.customer_id] = customer

    def get_customer(self, customer_id: str) -> Optional[Customer]:
        """Look up a customer by id."""
        return self._customers.get(customer_id)

    def get_link(self, short_code: str) -> Optional[ShortLink]:
        """Look up a short link by code."""
        return self._links.get(short_code)

    def save_link(self, link: ShortLink) -> None:
        """Store a short link, replacing any existing entry with the same code."""
        self._links[link.short_code] = link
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
