"""Infrastructure layer: configuration values for adapters."""
from dataclasses import dataclass
from typing import List, Tuple


@dataclass(frozen=True)
class PricingConfig:
    """Configuration holder for pricing tiers."""

    tiers: List[Tuple[float, float]]


def default_pricing_config() -> PricingConfig:
    """Return the standard tiered discount configuration."""
    return PricingConfig(tiers=[(0.0, 0.0), (100.0, 0.05), (500.0, 0.10)])