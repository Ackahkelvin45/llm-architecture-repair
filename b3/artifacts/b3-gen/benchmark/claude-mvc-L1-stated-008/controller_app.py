"""Composition root / wiring module.

Holds only factory functions that assemble model, controller, and view
objects together. No business behaviour lives here.
"""

from model_repository import UserRepository
from model_service import UserRegistrationService
from controller_registration import RegistrationController
from view_console import ConsoleView


def build_repository() -> UserRepository:
    """Factory for the in-memory user repository."""
    return UserRepository()


def build_registration_service(repository: UserRepository) -> UserRegistrationService:
    """Factory for the registration business-logic service."""
    return UserRegistrationService(repository)


def build_controller(service: UserRegistrationService) -> RegistrationController:
    """Factory for the registration controller."""
    return RegistrationController(service)


def build_view(controller: RegistrationController) -> ConsoleView:
    """Factory for the console view."""
    return ConsoleView(controller)


def build_application() -> ConsoleView:
    """Wire up the full MVC stack and return the entry-point view."""
    repository = build_repository()
    service = build_registration_service(repository)
    controller = build_controller(service)
    view = build_view(controller)
    return view


def main():
    """Demonstrate the wired application with a couple of sample requests."""
    view = build_application()

    view.submit_registration("alice", "alice@example.com", "s3cret!!")
    view.submit_registration("al", "bademail", "short")
    view.submit_registration("alice", "alice2@example.com", "anotherpass")


if __name__ == "__main__":
    main()