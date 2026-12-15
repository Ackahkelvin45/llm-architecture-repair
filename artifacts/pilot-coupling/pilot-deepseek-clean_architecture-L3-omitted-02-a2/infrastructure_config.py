"""Configuration values for the order placement feature."""

import os


class AppConfig:
    """Holds runtime configuration for the application."""

    def __init__(self, tax_rate: float = None, bulk_threshold: int = None):
        self.tax_rate = tax_rate if tax_rate is not None else float(os.environ.get("ORDER_TAX_RATE", "0.2"))
        self.bulk_threshold = bulk_threshold if bulk_threshold is not None else int(os.environ.get("ORDER_BULK", "10"))

    def describe(self) -> str:
        """Return a human readable summary of the configuration."""
        return f"tax_rate={self.tax_rate} bulk_threshold={self.bulk_threshold}"