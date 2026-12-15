"""Composition root: wires adapters into the application core."""

from adapters_console_notifier import ConsoleWelcomeNotifier
from adapters_memory_repository import InMemoryUserRepository
from core_models import RegistrationError
from core_service import UserRegistrationService


def build_service() -> UserRegistrationService:
    """Construct a fully wired user registration service."""
    repository = InMemoryUserRepository()
    notifier = ConsoleWelcomeNotifier()
    return UserRegistrationService(repository=repository, notifier=notifier)


def main() -> None:
    """Run a small demonstration of the registration feature."""
    service = build_service()

    service.register("alice@example.com", "Alice")
    service.register("bob@example.com", "Bob")

    found = service.find_user("alice@example.com")
    print("Lookup:", found)

    try:
        service.register("alice@example.com", "Alice Again")
    except RegistrationError as exc:
        print("Rejected as expected:", exc.message)

    try:
        service.register("not-an-email", "Carol")
    except RegistrationError as exc:
        print("Rejected as expected:", exc.message)


if __name__ == "__main__":
    main()