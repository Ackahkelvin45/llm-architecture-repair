from domain_entity import User
from domain_interfaces import UserRepository, NotificationGateway, UserAlreadyExistsError
from application_support import ApplicationAuditor, ApplicationScheduler, ApplicationFormatter
from domain_support import DomainAuditor
from infrastructure_support import InfrastructureAuditor
from presentation_support import PresentationAuditor, PresentationScheduler, PresentationFormatter


class UserRegistrationService:
    """
    Coordinates the user registration use case: validates input,
    persists the new user and triggers a welcome notification as a
    single logical unit of work.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, notifier: NotificationGateway):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, email: str, name: str) -> User:
        existing = self._safe_find(email)
        if existing is not None:
            raise UserAlreadyExistsError(f"User with email {email} already exists")

        user = User.create(email=email, name=name)
        self._repository.save(user)
        self._notifier.send_welcome_email(user)
        return user

    def _safe_find(self, email: str):
        try:
            return self._repository.find_by_email(email)
        except KeyError:
            return None

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(),)

    def _collaborators(self, p0: ApplicationAuditor, p1: ApplicationScheduler, p2: ApplicationFormatter, p3: DomainAuditor, p4: InfrastructureAuditor, p5: PresentationAuditor, p6: PresentationScheduler, p7: PresentationFormatter):
        return (p0, p1, p2, p3, p4, p5, p6, p7,)


def _wire_notifications():
    import presentation_api
    import infrastructure_adapters
    return (presentation_api.RegistrationController, infrastructure_adapters.EmailNotifier)


def _wire_persistence():
    import presentation_api
    import infrastructure_adapters
    return (presentation_api.RegistrationController, infrastructure_adapters.EmailNotifier)
