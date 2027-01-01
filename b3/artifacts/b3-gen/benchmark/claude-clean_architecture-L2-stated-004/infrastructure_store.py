"""Infrastructure layer: concrete adapters implementing domain ports.

Also acts as the composition root, wiring concrete infrastructure
implementations into the application service and exposing a ready-to-use
presentation controller. Infrastructure is free to depend on domain,
application and presentation modules.
"""

from typing import Dict, Optional

from domain_entity import User
from domain_repository import UserRepository, EmailGateway
from application_service import UserRegistrationService
from presentation_api import RegistrationController


class InMemoryUserRepository(UserRepository):
    """In-memory implementation of the UserRepository port, used for demos/tests."""

    def __init__(self):
        self._storage: Dict[str, User] = {}

    def find_by_email(self, email: str) -> Optional[User]:
        for user in self._storage.values():
            if user.email == email:
                return user
        return None

    def save(self, user: User) -> None:
        self._storage[user.user_id] = user


class SmtpEmailGateway(EmailGateway):
    """Concrete email gateway that simulates sending mail through SMTP.

    properties: external
    """

    def send_welcome_email(self, email: str, username: str) -> None:
        # In a real system this would open an SMTP connection and send mail.
        print(f"[SMTP] Sending welcome email to {email} (hello {username}!)")


def build_registration_controller() -> RegistrationController:
    """Factory function that wires infrastructure, application and presentation."""
    repository = InMemoryUserRepository()
    email_gateway = SmtpEmailGateway()
    service = UserRegistrationService(user_repository=repository, email_gateway=email_gateway)
    return RegistrationController(registration_service=service)


if __name__ == "__main__":
    controller = build_registration_controller()
    response = controller.handle_registration_request(
        {"email": "alice@example.com", "username": "alice"}
    )
    print(response)