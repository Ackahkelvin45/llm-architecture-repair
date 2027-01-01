"""Infrastructure adapters and composition root for user registration."""

from domain_repository import UserRepository
from domain_gateway import EmailGateway
from application_service import RegistrationService
from presentation_api import RegistrationController


class InMemoryUserRepository(UserRepository):
    """
    In-memory implementation of the UserRepository port, suitable for
    tests and demonstrations. A production deployment would replace
    this with a real database-backed adapter.
    """

    def __init__(self):
        self._users = {}

    def find_by_username(self, username):
        return self._users.get(username)

    def add(self, user):
        self._users[user.username] = user


class SmtpEmailGateway(EmailGateway):
    """
    Concrete EmailGateway adapter that would talk to an external SMTP
    relay or transactional email provider; simplified here to a
    console print for demonstration purposes.
    """

    def send_welcome_email(self, user):
        print(f"Sending welcome email to {user.email}")


def build_registration_controller():
    """
    Composition root: wires concrete infrastructure adapters into the
    application service and presentation controller.
    """
    repository = InMemoryUserRepository()
    gateway = SmtpEmailGateway()
    service = RegistrationService(repository, gateway)
    return RegistrationController(service)