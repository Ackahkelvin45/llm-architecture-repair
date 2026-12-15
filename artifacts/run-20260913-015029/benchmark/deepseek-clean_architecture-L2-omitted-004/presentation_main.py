"""Presentation layer entry point demonstrating the wired architecture."""

from __future__ import annotations

from presentation_api import RegistrationApi, build_app


def demo(api: RegistrationApi) -> None:
    """Exercise the registration flow end-to-end and print results."""
    print(api.post_register({"email": "Alice@Example.com", "name": "Alice", "password": "supersecret"}))
    print(api.post_register({"email": "bob@example.com", "name": "Bob", "password": "hunter2hunter2"}))
    print(api.post_register({"email": "alice@example.com", "name": "Alice2", "password": "anotherpass"}))
    print(api.post_register({"email": "bad-email", "name": "Eve", "password": "longenough1"}))
    print(api.post_deactivate({"email": "bob@example.com"}))
    print(api.get_users())


if __name__ == "__main__":
    demo(build_app())