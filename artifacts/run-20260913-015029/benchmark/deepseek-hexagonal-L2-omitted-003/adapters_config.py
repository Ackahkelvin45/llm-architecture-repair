"""Composition root wiring adapters to the application core."""

from adapters_api import UserRegistrationCli
from adapters_persistence import ConsoleNotificationAdapter, InMemoryUserRepository
from core_service import UserRegistrationService


def build_cli() -> UserRegistrationCli:
    """Wire the in-memory adapters to the registration service and CLI."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotificationAdapter()
    service = UserRegistrationService(repository=repository, notifier=notifier)
    return UserRegistrationCli(use_case=service)


if __name__ == "__main__":
    cli = build_cli()
    print(cli.handle("Ada Lovelace", "ada@example.com"))
    print(cli.handle("Grace Hopper", "grace@example.com"))
    print(cli.handle("Ada Again", "ada@example.com"))
    print(cli.handle("", "nobody@example.com"))