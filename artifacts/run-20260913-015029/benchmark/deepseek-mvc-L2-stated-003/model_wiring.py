"""Composition root wiring the auth feature together."""

from __future__ import annotations

from controller_api import ApiRouter
from controller_auth import AuthController, AuthService
from model_user import UserRepository
from view_cli import ConsoleView


class Application:
    """Assembles repository, service, controllers, and view."""

    def __init__(self) -> None:
        self.repository = UserRepository()
        self.service = AuthService(self.repository)
        self.controller = AuthController(self.service)
        self.view = ConsoleView(self.controller)
        self.router = ApiRouter(self.controller, self.view)


class ApplicationFactory:
    """Factory functions for building the wired application."""

    @staticmethod
    def create() -> Application:
        """Build a fully wired application instance."""
        return Application()


def create_application() -> Application:
    """Convenience factory returning a wired Application."""
    return ApplicationFactory.create()