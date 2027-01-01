"""Composition root for the user registration feature.

This module contains only factory functions (no classes) that wire the
concrete infrastructure adapters, the application service, and the
presentation controller together. Because it holds no business logic or
coupled classes, it is exempt from per-class coupling concerns and is
placed under the infrastructure role since it is the only layer with no
import restrictions against it.
"""
from infrastructure_store import InMemoryUserRepository, SequentialIdGenerator
from application_service import UserRegistrationService
from presentation_api import UserRegistrationController


def build_repository():
    """Factory for the concrete user repository adapter."""
    return InMemoryUserRepository()


def build_id_generator():
    """Factory for the concrete id generator."""
    return SequentialIdGenerator()


def build_registration_service():
    """Factory wiring the application service to its infrastructure deps."""
    repository = build_repository()
    id_generator = build_id_generator()
    return UserRegistrationService(repository, id_generator)


def build_controller():
    """Factory producing a fully wired presentation controller."""
    service = build_registration_service()
    return UserRegistrationController(service)


if __name__ == "__main__":
    controller = build_controller()
    response = controller.handle_register(
        {"username": "alice", "email": "alice@example.com"}
    )
    print(response)