"""Infrastructure layer composition root: wires all concrete dependencies.

Only this outermost module is allowed to know about every other layer at
once; it constructs concrete adapters and injects them into the
application service, then hands a ready-to-use controller to the caller.
"""

from infrastructure_adapters import InMemoryUserRepository, ConsoleEmailGateway
from application_service import UserRegistrationService
from presentation_api import RegistrationController


class ApplicationBootstrap:
    """Assembles the object graph for the user registration feature.

    properties: composition_root
    """

    def __init__(self) -> None:
        repository = InMemoryUserRepository()
        gateway = ConsoleEmailGateway()
        service = UserRegistrationService(repository, gateway)
        self.controller = RegistrationController(service)

    def run_demo(self) -> None:
        result = self.controller.handle_registration_request(
            {"user_id": "u1", "username": "alice", "email": "alice@example.com"}
        )
        print(result)

        duplicate_result = self.controller.handle_registration_request(
            {"user_id": "u2", "username": "alice2", "email": "alice@example.com"}
        )
        print(duplicate_result)


if __name__ == "__main__":
    bootstrap = ApplicationBootstrap()
    bootstrap.run_demo()