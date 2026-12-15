"""Concrete identifier generator implementations."""

from application_interfaces import IdGenerator


class SequentialIdGenerator(IdGenerator):
    """Generates simple, sequential, prefixed identifiers.

    Useful for deterministic tests; a production system might instead
    use UUIDs or database-generated sequences.
    """

    def __init__(self, prefix: str = "ORD"):
        self._prefix = prefix
        self._counter = 0

    def generate(self) -> str:
        self._counter += 1
        return f"{self._prefix}-{self._counter:06d}"