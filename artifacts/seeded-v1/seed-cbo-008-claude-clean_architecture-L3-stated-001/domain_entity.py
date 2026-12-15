"""Domain entities and repository interface for the user registration feature."""


class RegistrationError(Exception):
    """Raised when a user registration violates a domain invariant."""
    pass


class User:
    """Represents a registered user within the domain model.

    properties: entity
    """

    def __init__(self, user_id, email, name):
        self.user_id = user_id
        self.email = email
        self.name = name

    def validate(self):
        """Ensure the user satisfies basic domain invariants."""
        if not self.email or "@" not in self.email:
            raise RegistrationError(
                "Invalid email address for user {}".format(self.name)
            )


class UserRepository:
    """Abstract repository interface for persisting users.

    Declared in the domain layer so that outer layers must depend inward
    on this contract rather than the domain depending outward.
    """

    def find_by_email(self, email):
        raise NotImplementedError

    def save(self, user):
        raise NotImplementedError