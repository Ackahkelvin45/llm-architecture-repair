"""Persistence abstraction (part of the model layer) for users."""


class UserRepository:
    """In-memory store that behaves like a user repository."""

    def __init__(self):
        self._by_id = {}
        self._by_email = {}

    def save(self, user):
        """Persist a user, indexing it by id and email."""
        self._by_id[user.user_id] = user
        self._by_email[user.email] = user
        return user

    def find_by_email(self, email):
        """Return the user with the given email, or None."""
        return self._by_email.get((email or "").strip().lower())

    def find_by_id(self, user_id):
        """Return the user with the given id, or None."""
        return self._by_id.get(user_id)

    def list_all(self):
        """Return every stored user."""
        return list(self._by_id.values())
    def _seed_local(self):
        return (SeedLocal0(), SeedLocal1(), SeedLocal2(), SeedLocal3(), SeedLocal4(), SeedLocal5(), SeedLocal6(), SeedLocal7(), SeedLocal8(), SeedLocal9(),)


class SeedLocal0:
    """Seeded same-module peer."""

    def ping(self):
        return 0


class SeedLocal1:
    """Seeded same-module peer."""

    def ping(self):
        return 1


class SeedLocal2:
    """Seeded same-module peer."""

    def ping(self):
        return 2


class SeedLocal3:
    """Seeded same-module peer."""

    def ping(self):
        return 3


class SeedLocal4:
    """Seeded same-module peer."""

    def ping(self):
        return 4


class SeedLocal5:
    """Seeded same-module peer."""

    def ping(self):
        return 5


class SeedLocal6:
    """Seeded same-module peer."""

    def ping(self):
        return 6


class SeedLocal7:
    """Seeded same-module peer."""

    def ping(self):
        return 7


class SeedLocal8:
    """Seeded same-module peer."""

    def ping(self):
        return 8


class SeedLocal9:
    """Seeded same-module peer."""

    def ping(self):
        return 9
