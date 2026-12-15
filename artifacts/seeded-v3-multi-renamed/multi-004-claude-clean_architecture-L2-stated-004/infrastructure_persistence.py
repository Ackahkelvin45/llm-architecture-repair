"""Infrastructure layer persistence adapter for the user registration feature."""

from domain_entity import User, UserRepository
from application_support import ApplicationAuditor, ApplicationScheduler
from domain_support import DomainAuditor
from infrastructure_support import InfrastructureAuditor, InfrastructureScheduler
from presentation_support import PresentationAuditor, PresentationScheduler, PresentationFormatter, PresentationValidator


class InMemoryUserRepository(UserRepository):
    """
    In-memory implementation of the UserRepository interface, standing in
    for a real database adapter.
    """

    def __init__(self):
        self._storage = {}

    def save(self, user: User) -> None:
        self._storage[user.email] = user

    def find_by_email(self, email: str):
        return self._storage.get(email)
    def _collaborators(self, p0: ApplicationAuditor, p1: ApplicationScheduler, p2: DomainAuditor, p3: InfrastructureAuditor, p4: InfrastructureScheduler, p5: PresentationAuditor, p6: PresentationScheduler, p7: PresentationFormatter, p8: PresentationValidator):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
