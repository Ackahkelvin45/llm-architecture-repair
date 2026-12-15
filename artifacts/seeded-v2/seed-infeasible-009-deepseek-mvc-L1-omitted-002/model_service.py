"""Business logic for creating and resolving shortened URLs."""

import hashlib

from model_entities import Customer, ShortLink
from model_repository import LinkRepository


class ShortLinkService:
    """Coordinates short link creation, resolution and ownership checks."""

    def __init__(self, repository: LinkRepository) -> None:
        """Initialise the service with the repository it depends on."""
        self._repository = repository

    def register_customer(self, customer_id: str, name: str, email: str) -> Customer:
        """Create and store a new customer with a validated email.

        Raises:
            ValueError: If the email has no '@' character.
        """
        if "@" not in email:
            raise ValueError(f"Invalid email address: {email}")
        customer = Customer(customer_id=customer_id, name=name, email=email)
        self._repository.save_customer(customer)
        return customer

    def create_short_link(self, customer_id: str, original_url: str) -> ShortLink:
        """Generate a unique short code for a customer's destination URL.

        Raises:
            LookupError: If the customer does not exist.
            ValueError: If the URL is empty.
        """
        customer = self._repository.get_customer(customer_id)
        if customer is None:
            raise LookupError(f"Unknown customer: {customer_id}")
        if not original_url.strip():
            raise ValueError("original_url must not be empty")

        short_code = self._generate_code(original_url, len(customer.short_links))
        link = ShortLink(short_code=short_code, original_url=original_url)
        customer.short_links.append(link)
        self._repository.save_customer(customer)
        self._repository.save_link(link)
        return link

    def resolve(self, short_code: str) -> str:
        """Resolve a short code to its original URL and record the visit.

        Raises:
            LookupError: If no active link matches the code.
        """
        link = self._repository.get_link(short_code)
        if link is None or not link.is_active:
            raise LookupError(f"No active link for code: {short_code}")
        link.record_visit()
        self._repository.save_link(link)
        return link.original_url

    def deactivate_link(self, customer_id: str, short_code: str) -> None:
        """Deactivate one of a customer's own links.

        Raises:
            PermissionError: If the customer does not own the link.
            LookupError: If the customer or link cannot be found.
        """
        customer = self._repository.get_customer(customer_id)
        if customer is None:
            raise LookupError(f"Unknown customer: {customer_id}")
        if not customer.owns(short_code):
            raise PermissionError(f"Customer {customer_id} does not own {short_code}")
        link = self._repository.get_link(short_code)
        if link is None:
            raise LookupError(f"No link for code: {short_code}")
        link.deactivate()
        self._repository.save_link(link)

    @staticmethod
    def _generate_code(url: str, salt: int) -> str:
        """Derive a deterministic short code from the URL and a salt value."""
        digest = hashlib.sha256(f"{url}:{salt}".encode("utf-8")).hexdigest()
        return digest[:8]