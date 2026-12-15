from application_interfaces import IdGenerator


class SequentialIdGenerator(IdGenerator):
    """Concrete IdGenerator that produces sequential, prefixed order ids."""

    def __init__(self, prefix="order"):
        self._counter = 0
        self._prefix = prefix

    def next_id(self):
        self._counter += 1
        return f"{self._prefix}-{self._counter}"