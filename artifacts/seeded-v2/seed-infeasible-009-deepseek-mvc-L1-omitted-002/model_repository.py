"""Abstraction over storage for the URL shortening feature."""

from abc import ABC, abstractmethod
from typing import Optional

from model_entities import Customer, ShortLink


class LinkRepository(ABC):
    """Persistence port for customers and their short links."""

    @abstractmethod
    def save_customer(self, customer: Customer) -> None:
        """Persist the given customer, inserting or updating it."""

    @abstractmethod
    def get_customer(self, customer_id: str) -> Optional[Customer]:
        """Return the customer with the given id, or None."""

    @abstractmethod
    def get_link(self, short_code: str) -> Optional[ShortLink]:
        """Return the link with the given short code, or None."""

    @abstractmethod
    def save_link(self, link: ShortLink) -> None:
        """Persist the given link."""