"""Composition root wiring the registration feature together."""

from model_store import UserStore
from model_registration_service import RegistrationService
from view_registration import RegistrationView
from controller_registration import RegistrationController


def build_controller():
    """Construct a fully wired registration controller."""
    store = UserStore()
    service = RegistrationService(store)
    view = RegistrationView()
    return RegistrationController(service, view)


def main():
    """Run a small demonstration of the registration feature."""
    controller = build_controller()
    print(controller.handle_register({
        "username": "alice",
        "email": "alice@example.com",
        "password": "supersecret",
    }))
    print(controller.handle_register({
        "username": "alice",
        "email": "other@example.com",
        "password": "supersecret",
    }))
    print(controller.handle_list_users())


if __name__ == "__main__":
    main()