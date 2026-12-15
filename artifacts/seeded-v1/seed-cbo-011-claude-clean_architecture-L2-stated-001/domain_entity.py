"""Domain entities and domain-level exceptions for the user registration feature."""
from application_seedpeers import SeedPeerApplication0
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1, SeedPeerDomain2, SeedPeerDomain3, SeedPeerDomain4
from infrastructure_seedpeers import SeedPeerInfrastructure0
from presentation_seedpeers import SeedPeerPresentation0, SeedPeerPresentation1, SeedPeerPresentation2


class DomainError(Exception):
    """Base class for all domain errors."""


class UserAlreadyExistsError(DomainError):
    """Raised when attempting to register a user that already exists."""


class InvalidUserDataError(DomainError):
    """Raised when user data violates a domain invariant."""

    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerDomain0, p2: SeedPeerDomain1, p3: SeedPeerDomain2, p4: SeedPeerDomain3, p5: SeedPeerDomain4, p6: SeedPeerInfrastructure0, p7: SeedPeerPresentation0, p8: SeedPeerPresentation1, p9: SeedPeerPresentation2):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)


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