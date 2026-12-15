"""Ports for translating between storage records and core entities.

Kept separate from the repository ports so that core-facing mapping
concerns do not leak into storage concerns.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict


class ports_ProductMapper(ABC):
    """Abstract converter between record dictionaries and core products."""

    @abstractmethod
    def to_core(self, record: Dict) -> Any:
        """Build a core product from a stored record."""

    @abstractmethod
    def from_core(self, product: Any) -> Dict:
        """Flatten a core product into a storable record."""