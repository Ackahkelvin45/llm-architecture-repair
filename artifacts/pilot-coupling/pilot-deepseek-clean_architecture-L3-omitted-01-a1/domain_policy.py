"""Domain layer: pricing and discount policies."""
from domain_entity import Money, DomainError


class PricingPolicy:
    """Calculates discounts from an order total using tiered rates."""

    def __init__(self, tiers: list) -> None:
        """Create a policy from a list of (threshold, rate) tuples."""
        if not tiers:
            raise DomainError("pricing policy requires at least one tier")
        self._tiers = sorted(tiers, key=lambda t: t[0])

    def discount_for(self, total: Money) -> Money:
        """Return the applicable discount for the given order total."""
        rate = 0.0
        for threshold, tier_rate in self._tiers:
            if total.amount >= threshold:
                rate = tier_rate
        return Money(round(total.amount * rate, 2))