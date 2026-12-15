"""In-memory storage engine simulating a database for the infrastructure layer."""
import threading
from typing import Dict, Optional


class InMemoryDataStore:
    """Thread-safe in-memory key-value storage used by repository implementations."""

    def __init__(self):
        self._lock = threading.Lock()
        self._tables: Dict[str, Dict[str, object]] = {}

    def _table(self, name: str) -> Dict[str, object]:
        return self._tables.setdefault(name, {})

    def put(self, table: str, key: str, value: object) -> None:
        with self._lock:
            self._table(table)[key] = value

    def get(self, table: str, key: str) -> Optional[object]:
        with self._lock:
            return self._table(table).get(key)

    def delete(self, table: str, key: str) -> None:
        with self._lock:
            self._table(table).pop(key, None)

    def all(self, table: str):
        with self._lock:
            return list(self._table(table).values())