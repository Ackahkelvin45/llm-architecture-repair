class InMemoryDataStore:
    """Generic in-memory key-value store simulating persistent storage."""

    def __init__(self):
        self._data = {}

    def save(self, key, value):
        self._data[key] = value

    def get(self, key):
        return self._data.get(key)

    def get_all(self):
        return list(self._data.values())

    def exists(self, key):
        return key in self._data

    def delete(self, key):
        if key in self._data:
            del self._data[key]