"""Composition root wiring adapters into the application service."""

from application_service import RegistrationService
from infrastructure_store import InMemoryUserRepository, Sha256PasswordHasher
from presentation_api import RegistrationAPI


def build_registration_api() -> RegistrationAPI:
    """Assemble the object graph for the registration feature."""
    repository = InMemoryUserRepository()
    hasher = Sha256PasswordHasher()
    service = RegistrationService(repository=repository, hasher=hasher)
    return RegistrationAPI(service=service)


if __name__ == "__main__":
    api = build_registration_api()
    print(api.register("alice", "alice@example.com", "supersecret"))
    print(api.register("alice", "other@example.com", "supersecret"))