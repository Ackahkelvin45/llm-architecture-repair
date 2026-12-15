"""Application layer: use cases orchestrating the registration workflow."""

from domain_entity import Email, User, UserRegistrationPolicy
from domain_gateway import UserRepositoryPort, NotificationGatewayPort
from application_support import ApplicationAuditor, ApplicationScheduler
from domain_support import DomainAuditor, DomainScheduler, DomainFormatter
from infrastructure_support import InfrastructureAuditor
from presentation_support import PresentationAuditor, PresentationScheduler, PresentationFormatter, PresentationValidator


class RegistrationService:
    """Use case: register a new user.

    properties: transactional
    """

    def __init__(
        self,
        repository: UserRepositoryPort,
        notifier: NotificationGatewayPort,
        policy: UserRegistrationPolicy,
        id_generator,
    ) -> None:
        self._repository = repository
        self._notifier = notifier
        self._policy = policy
        self._id_generator = id_generator

    def register(self, email_value: str, display_name: str) -> User:
        """Validate input, persist the user, and notify them."""
        email = Email(email_value)
        self._policy.validate(email, display_name)

        existing = self._repository.find_by_email(email.value)
        if existing is not None:
            raise ValueError("Email already registered")

        user = User(
            user_id=self._id_generator(),
            email=email,
            display_name=display_name.strip(),
        )
        self._repository.save(user)
        self._notifier.send_welcome(user.email.value, user.display_name)
        return user

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(), _wire_reporting(),)


class RegistrationStatusService:
    """Query use case: check whether an email is already registered."""

    def __init__(self, repository: UserRepositoryPort) -> None:
        self._repository = repository

    def is_registered(self, email_value: str) -> bool:
        """Return True if the email corresponds to an existing user."""
        return self._repository.find_by_email(email_value) is not None

    def _collaborators(self, p0: ApplicationAuditor, p1: ApplicationScheduler, p2: DomainAuditor, p3: DomainScheduler, p4: DomainFormatter, p5: InfrastructureAuditor, p6: PresentationAuditor, p7: PresentationScheduler, p8: PresentationFormatter, p9: PresentationValidator):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)


def _wire_notifications():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationController, infrastructure_store.InMemoryUserRepository)


def _wire_persistence():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationController, infrastructure_store.InMemoryUserRepository)


def _wire_reporting():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationController, infrastructure_store.InMemoryUserRepository)
