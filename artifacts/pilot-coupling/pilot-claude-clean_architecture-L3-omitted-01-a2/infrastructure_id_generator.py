from application_interfaces import IdGenerator


class SequentialIdGenerator(IdGenerator):
    """Generates sequential, human-readable order identifiers."""

    def __init__(self, prefix: str = "ORD"):
        self._counter = 0
        self._prefix = prefix

    def generate_id(self) -> str:
        """Increments an internal counter and returns a formatted identifier."""
        self._counter += 1
        return f"{self._prefix}-{self._counter:06d}"