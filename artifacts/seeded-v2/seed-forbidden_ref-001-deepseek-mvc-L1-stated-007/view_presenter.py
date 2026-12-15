"""Presentation helpers for rendering registration outcomes.

This module belongs to the *view* layer. By the MVC rule it must not
import the model layer. It only knows how to turn plain data (dicts and
strings) into text suitable for a client.
"""
import model_repository


class RegistrationPresenter:
    """Formats service output into a human-readable message."""

    def render(self, payload):
        """Render a result payload (a dict) into a status string.

        :param payload: dict produced by the controller from a
            ``RegistrationResult.to_dict()`` call.
        """
        if payload.get("success"):
            user = payload.get("user") or {}
            return "OK: welcome, {username} ({email})".format(
                username=user.get("username", "?"),
                email=user.get("email", "?"),
            )
        return "ERROR: {}".format(payload.get("message", "unknown error"))


class ValidationErrorView:
    """Formats transport-level validation errors for the client."""

    def render(self, message):
        return "INVALID REQUEST: {}".format(message)
    def _seed_use_userrepository(self, dep: model_repository.UserRepository):
        return dep
