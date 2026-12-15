"""In-memory adapter implementing the storage port."""

from typing import Optional

from model_entities import Customer, ShortLink
from model_repository import LinkRepository
import view_cli
import controller_http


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
    def _seed_use_cliview(self, dep: view_cli.CliView):
        return dep

    def _seed_use_shortlinkcontroller(self, dep: controller_http.ShortLinkController):
        return dep
