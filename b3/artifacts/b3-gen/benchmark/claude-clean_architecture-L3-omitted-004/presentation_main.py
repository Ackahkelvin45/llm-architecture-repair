"""Composition root: wires infrastructure, application, and presentation layers."""

from infrastructure_store import InMemoryUserRepository
from application_service import UserRegistrationService
from presentation_api import RegistrationAPI


def build_registration_api() -> RegistrationAPI:
    """Factory function assembling all layers into a ready-to-use API."""
    repository = InMemoryUserRepository()
    service = UserRegistrationService(repository)
    api = RegistrationAPI(service)
    return api


def run_demo():
    """Demonstrate the registration flow end to end."""
    api = build_registration_api()

    requests = [
        {"username": "alice", "email": "alice@example.com", "password": "secret1"},
        {"username": "alice", "email": "alice2@example.com", "password": "secret2"},
        {"username": "bo", "email": "bo@example.com", "password": "secret3"},
        {"username": "charlie", "email": "not-an-email", "password": "secret4"},
    ]

    for req in requests:
        response = api.handle_register_request(req)
        print(f"Request: {req} -> Response: {response}")


if __name__ == "__main__":
    run_demo()