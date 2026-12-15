"""Domain policies for pricing and discounting order baskets."""

from __future__ import annotations

from typing import List, Optional, Protocol

from domain_entity import Money, OrderLine


class PricingPolicy:
    """Calculates totals for a basket of order lines."""

    def total_for(self, lines: List[OrderLine]) -> Money:
        """Sum the extended prices of `lines` into a single total."""
        total = Money(0)
        for line in lines:
            total = total.plus(line.subtotal())
        return total


class DiscountPolicy(Protocol):
    """Strategy interface for applying a discount to a subtotal."""

    def apply(self, subtotal: Money, code: Optional[str]) -> Money:
        """Return the discounted total for `subtotal` under `code`."""


class NoDiscountPolicy:
    """Discount strategy that never changes the subtotal."""

    def apply(self, subtotal: Money, code: Optional[str]) -> Money:
        """Return `subtotal` unchanged."""
        return subtotal


class PercentDiscountPolicy:
    """Applies a fixed percentage discount when the code matches."""

    def __init__(self, code: str, percent: int) -> None:
        if percent < 0 or percent > 100:
            raise ValueError("percent must be between 0 and 100")
        self._code = code
        self._percent = percent

    def apply(self, subtotal: Money, code: Optional[str]) -> Money:
        """Discount `subtotal` by the configured percent when `code` matches."""
        if code is not None and code.strip().upper() == self._code.upper():
            return subtotal.apply_percentage(self._percent)
        return subtotal