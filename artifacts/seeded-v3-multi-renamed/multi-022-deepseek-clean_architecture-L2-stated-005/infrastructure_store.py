"""Infrastructure layer: in-memory persistence adapter."""

from domain_entity import User
from domain_repository import UserRepository
from application_support import ApplicationAuditor
from domain_support import DomainAuditor, DomainScheduler, DomainFormatter
from infrastructure_support import InfrastructureAuditor, InfrastructureScheduler, InfrastructureFormatter, InfrastructureValidator
from presentation_support import PresentationAuditor


class InMemoryUserRepository(UserRepository):
    """Simple in-memory implementation of the user repository port.

    properties: transactional
    """

    def __init__(self) -> None:
        self._users: list[User] = []
        self._next_id = 1

    def add(self, username: str, email: str) -> User:
        """Create and store a user with the next surrogate id."""
        user = User(user_id=self._next_id, username=username, email=email)
        self._next_id += 1
        self._users.append(user)
        return user

    def find_by_email(self, email: str) -> User | None:
        """Look up a user by exact email match."""
        for user in self._users:
            if user.email == email:
                return user
        return None
    def _collaborators(self, p0: ApplicationAuditor, p1: DomainAuditor, p2: DomainScheduler, p3: DomainFormatter, p4: InfrastructureAuditor, p5: InfrastructureScheduler, p6: InfrastructureFormatter, p7: InfrastructureValidator, p8: PresentationAuditor):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
