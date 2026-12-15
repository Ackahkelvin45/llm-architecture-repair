"""Infrastructure layer: composition root wiring all layers together."""
from infrastructure_adapters import InMemoryUserRepository, ConsoleEmailGateway
from application_service import UserRegistrationService
from presentation_api import UserRegistrationController


class ApplicationBootstrap:
    """Composition root that wires infrastructure, application and
    presentation layers together.

    This is the only place allowed to know about concrete
    infrastructure implementations and to hand them to the
    application/presentation layers via dependency injection.
    """

    @staticmethod
    def create_controller() -> UserRegistrationController:
        repository = InMemoryUserRepository()
        gateway = ConsoleEmailGateway()
        service = UserRegistrationService(repository, gateway)
        return UserRegistrationController(service)


if __name__ == "__main__":
    controller = ApplicationBootstrap.create_controller()
    result = controller.handle_register_request(
        {"username": "alice", "email": "alice@example.com"}
    )
    print(result)

    duplicate_result = controller.handle_register_request(
        {"username": "alice", "email": "alice2@example.com"}
    )
    print(duplicate_result)