"""Concrete identifier generation strategies."""

from application_interfaces import IdGenerator


class SequentialIdGenerator(IdGenerator):
    """Generates simple sequential identifiers prefixed with a tag."""

    def __init__(self, prefix: str = "ORD"):
        self._prefix = prefix
        self._counter = 0

    def next_id(self) -> str:
        """Increment the internal counter and return a formatted id."""
        self._counter += 1
        return f"{self._prefix}-{self._counter:06d}"