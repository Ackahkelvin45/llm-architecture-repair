"""Infrastructure implementation of the IdGenerator contract."""
from domain_repository import IdGenerator


class SequentialIdGenerator(IdGenerator):
    """Generates simple incrementing string identifiers, prefixed for readability."""

    def __init__(self, prefix="ORD"):
        self._prefix = prefix
        self._counter = 0

    def next_id(self):
        self._counter += 1
        return f"{self._prefix}-{self._counter:06d}"