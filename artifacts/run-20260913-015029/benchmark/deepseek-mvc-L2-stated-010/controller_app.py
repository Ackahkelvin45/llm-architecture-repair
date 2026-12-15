"""Wiring module: composition root exposing factory functions only."""

from __future__ import annotations

from controller_auth import AuthService, AuthController
from model_user import UserRepository
from model_session import SessionRegistry
from view_auth import AuthView


def build_app() -> AuthView:
    """Wire model, controller and view together and return the view."""
    users = UserRepository()
    sessions = SessionRegistry()
    service = AuthService(users, sessions)
    controller = AuthController(service)
    return AuthView(controller)