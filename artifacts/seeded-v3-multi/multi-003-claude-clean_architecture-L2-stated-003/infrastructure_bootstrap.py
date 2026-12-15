from infrastructure_adapters import InMemoryUserRepository, SmtpEmailGateway
from application_service import RegisterUserService
from presentation_api import UserRegistrationController


class ApplicationBootstrap:
    """Composition root wiring concrete adapters into the application.

    Only this outer-most module is allowed to know about both the
    infrastructure implementations and the presentation layer; it
    assembles them and hands a ready-to-use controller back to callers.
    """

    @staticmethod
    def create_controller() -> UserRegistrationController:
        repository = InMemoryUserRepository()
        email_gateway = SmtpEmailGateway()
        service = RegisterUserService(repository, email_gateway)
        return UserRegistrationController(service)


if __name__ == "__main__":
    controller = ApplicationBootstrap.create_controller()

    response = controller.handle_register_request(
        {"username": "jdoe", "email": "jdoe@example.com", "password": "s3cret"}
    )
    print(response)

    duplicate_response = controller.handle_register_request(
        {"username": "jdoe", "email": "jdoe2@example.com", "password": "s3cret"}
    )
    print(duplicate_response)