"""Concrete identifier generator implementations."""

from application_interfaces import IdGenerator


class SequentialIdGenerator(IdGenerator):
    """Simple sequential identifier generator implementation."""

    def __init__(self, prefix="ID"):
        self._prefix = prefix
        self._counter = 0

    def generate(self) -> str:
        self._counter += 1
        return f"{self._prefix}-{self._counter:06d}"