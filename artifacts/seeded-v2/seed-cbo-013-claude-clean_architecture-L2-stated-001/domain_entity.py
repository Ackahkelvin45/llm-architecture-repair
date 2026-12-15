"""Domain entities and domain-level exceptions for the user registration feature."""
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1, SeedPeerDomain2, SeedPeerDomain3, SeedPeerDomain4
from presentation_seedpeers import SeedPeerPresentation0, SeedPeerPresentation1


class DomainError(Exception):
    """Base class for all domain errors."""


class UserAlreadyExistsError(DomainError):
    """Raised when attempting to register a user that already exists."""


class InvalidUserDataError(DomainError):
    """Raised when user data violates a domain invariant."""


class User:
    """Represents a registered user within the domain model.

    properties: entity
    """

    def __init__(self, user_id: str, email: str, username: str):
        if not email or "@" not in email:
            raise InvalidUserDataError("Invalid email address")
        if not username:
            raise InvalidUserDataError("Username must not be empty")
        self.user_id = user_id
        self.email = email
        self.username = username

    def __repr__(self):
        return f"User(id={self.user_id}, email={self.email}, username={self.username})"
    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerDomain0, p3: SeedPeerDomain1, p4: SeedPeerDomain2, p5: SeedPeerDomain3, p6: SeedPeerDomain4, p7: SeedPeerPresentation0, p8: SeedPeerPresentation1):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
