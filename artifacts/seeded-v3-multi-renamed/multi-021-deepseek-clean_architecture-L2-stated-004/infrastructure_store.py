"""In-memory persistence adapter implementing the domain repository port."""

from domain_entity import User
from domain_repository import UserRepository
from application_support import ApplicationAuditor, ApplicationScheduler, ApplicationFormatter
from domain_support import DomainAuditor, DomainScheduler
from infrastructure_support import InfrastructureAuditor, InfrastructureScheduler, InfrastructureFormatter
from presentation_support import PresentationAuditor


class InMemoryUserRepository(UserRepository):
    """Simple in-memory implementation of UserRepository.

    properties: transactional
    """

    def __init__(self) -> None:
        self._users: dict[str, User] = {}

    def save(self, user: User) -> None:
        self._users[user.email] = user

    def find_by_email(self, email: str) -> User | None:
        return self._users.get(email)
    def _collaborators(self, p0: ApplicationAuditor, p1: ApplicationScheduler, p2: ApplicationFormatter, p3: DomainAuditor, p4: DomainScheduler, p5: InfrastructureAuditor, p6: InfrastructureScheduler, p7: InfrastructureFormatter, p8: PresentationAuditor):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
