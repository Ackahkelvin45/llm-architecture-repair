"""In-memory persistence classes standing in for a real database layer."""

from model_exceptions import NotFoundError


class InMemoryRepository:
    """Generic thread-unsafe in-memory store with auto incrementing ids."""

    def __init__(self):
        self._store = {}
        self._next_id = 1

    def next_id(self):
        """Reserve and return the next unique identifier."""
        identifier = self._next_id
        self._next_id += 1
        return identifier

    def add(self, entity):
        """Persist a brand new entity, keyed by its `.id` attribute."""
        self._store[entity.id] = entity
        return entity

    def get(self, entity_id):
        """Fetch an entity or raise NotFoundError if it does not exist."""
        if entity_id not in self._store:
            raise NotFoundError(f"Entity with id {entity_id} was not found.")
        return self._store[entity_id]

    def all(self):
        """Return every stored entity as a list."""
        return list(self._store.values())

    def save(self, entity):
        """Persist changes to an already existing entity."""
        self._store[entity.id] = entity


class UserRepository(InMemoryRepository):
    """Repository specialised for User entities."""

    def find_by_email(self, email):
        for user in self.all():
            if user.email == email:
                return user
        return None


class ProductRepository(InMemoryRepository):
    """Repository specialised for Product entities."""


class OrderRepository(InMemoryRepository):
    """Repository specialised for Order entities."""

    def find_by_user(self, user_id):
        return [order for order in self.all() if order.user_id == user_id]