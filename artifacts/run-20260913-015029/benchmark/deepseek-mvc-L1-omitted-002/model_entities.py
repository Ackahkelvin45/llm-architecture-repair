"""Domain entities for the URL shortening feature.

These classes carry the domain state and the pure business rules that do not
depend on any framework or infrastructure concern.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class ShortLink:
    """A shortened link pairing a short code with its original destination URL."""

    short_code: str
    original_url: str
    created_at: datetime = field(default_factory=datetime.utcnow)
    hits: int = 0
    is_active: bool = True

    def record_visit(self) -> None:
        """Register a single visit against this link if it is still active.

        Raises:
            ValueError: If the link has been deactivated.
        """
        if not self.is_active:
            raise ValueError(f"Link '{self.short_code}' is deactivated")
        self.hits += 1

    def deactivate(self) -> None:
        """Deactivate the link so it can no longer be resolved."""
        self.is_active = False


@dataclass
class Customer:
    """A customer of the URL shortening service."""

    customer_id: str
    name: str
    email: str
    short_links: list[ShortLink] = field(default_factory=list)

    def owns(self, short_code: str) -> bool:
        """Return True when one of this customer's links matches the code."""
        return any(link.short_code == short_code for link in self.short_links)

    def find_link(self, short_code: str) -> Optional[ShortLink]:
        """Return the customer's link for the given short code, if any."""
        for link in self.short_links:
            if link.short_code == short_code:
                return link
        return None