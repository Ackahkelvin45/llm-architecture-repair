from application_ports import IdGeneratorPort


class SequentialIdGenerator(IdGeneratorPort):
    """Generates sequential unique identifiers starting from a configurable seed."""

    def __init__(self, seed=1):
        self._current = seed

    def next_id(self):
        value = self._current
        self._current += 1
        return value