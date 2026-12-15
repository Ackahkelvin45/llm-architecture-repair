import itertools

from application_ports import IdGenerator


class SequentialIdGenerator(IdGenerator):
    """Generates simple, incrementing string identifiers for new orders."""

    def __init__(self, prefix: str = "ORD"):
        self._prefix = prefix
        self._counter = itertools.count(1)

    def new_id(self) -> str:
        return f"{self._prefix}-{next(self._counter):05d}"