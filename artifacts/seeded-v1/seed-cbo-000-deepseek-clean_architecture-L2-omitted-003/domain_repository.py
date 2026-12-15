"""Domain layer port definitions for persistence.

These abstract contracts belong to the domain: they describe *what* the
business needs, not *how* it is implemented.
"""

from abc import ABC, abstractmethod

from domain_entity import User
from application_seedpeers import SeedPeerApplication0
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1, SeedPeerDomain2, SeedPeerDomain3, SeedPeerDomain4
from infrastructure_seedpeers import SeedPeerInfrastructure0
from presentation_seedpeers import SeedPeerPresentation0, SeedPeerPresentation1, SeedPeerPresentation2


class DuplicateUserError(Exception):
    """Raised when attempting to store a user whose email already exists."""

    def _seed_couplings(self):
        return (SeedPeerApplication0(), SeedPeerDomain0(), SeedPeerDomain1(), SeedPeerDomain2(), SeedPeerDomain3(), SeedPeerDomain4(), SeedPeerInfrastructure0(), SeedPeerPresentation0(), SeedPeerPresentation1(), SeedPeerPresentation2(),)


class UserRepository(ABC):
    """Abstract persistence port for User aggregates."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user."""

    @abstractmethod
    def exists(self, email: str) -> bool:
        """Return True if a user with the given email is already stored."""