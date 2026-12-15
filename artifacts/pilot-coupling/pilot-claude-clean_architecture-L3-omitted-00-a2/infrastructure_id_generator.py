import itertools
from application_interfaces import IdGenerator


class SequentialIdGenerator(IdGenerator):
    """Simple sequential ID generator acting as a concrete infrastructure adapter."""

    def __init__(self):
        self._counter = itertools.count(1)

    def next_id(self, prefix: str = "") -> str:
        n = next(self._counter)
        return f"{prefix}-{n:06d}" if prefix else str(n)