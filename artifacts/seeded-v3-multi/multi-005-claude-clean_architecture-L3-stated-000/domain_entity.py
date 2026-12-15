"""Domain entities for the user registration feature."""
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1, SeedPeerApplication2
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1, SeedPeerDomain2, SeedPeerDomain3, SeedPeerDomain4
from presentation_seedpeers import SeedPeerPresentation0


class DomainError(Exception):
    """Raised when a domain invariant is violated."""


class User:
    """Represents a registered user in the system.

    properties: entity
    """

    def __init__(self, user_id: str, email: str, name: str):
        if not email or "@" not in email:
            raise DomainError(f"Invalid email address: {email}")
        if not name:
            raise DomainError("User name must not be empty")
        self.user_id = user_id
        self.email = email
        self.name = name

    def __repr__(self):
        return f"User(id={self.user_id}, email={self.email}, name={self.name})"
    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerApplication2, p3: SeedPeerDomain0, p4: SeedPeerDomain1, p5: SeedPeerDomain2, p6: SeedPeerDomain3, p7: SeedPeerDomain4, p8: SeedPeerPresentation0):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
