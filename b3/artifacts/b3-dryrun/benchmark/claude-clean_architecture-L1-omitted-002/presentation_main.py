from application_service import RegistrationService
from infrastructure_store import InMemoryUserRepository, Sha256PasswordHasher
from presentation_api import RegistrationController


def create_registration_controller() -> RegistrationController:
    """Factory assembling infrastructure, application, and presentation layers."""
    repository = InMemoryUserRepository()
    hasher = Sha256PasswordHasher()
    service = RegistrationService(repository, hasher)
    return RegistrationController(service)


def run_demo():
    """Factory-driven demo exercising the registration flow end to end."""
    controller = create_registration_controller()

    first = controller.handle_register_request(
        {"username": "alice", "email": "alice@example.com", "password": "secret123"}
    )
    print("First registration:", first)

    duplicate = controller.handle_register_request(
        {"username": "alice2", "email": "alice@example.com", "password": "anotherpass"}
    )
    print("Duplicate registration:", duplicate)

    invalid = controller.handle_register_request(
        {"username": "bo", "email": "not-an-email", "password": "secret123"}
    )
    print("Invalid registration:", invalid)


if __name__ == "__main__":
    run_demo()