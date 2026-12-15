"""
Composition root. Infrastructure is the only layer allowed to know about
all concrete pieces, so wiring happens here.
"""

from infrastructure_store import (
    ConsoleRegistrationNotifier,
    InMemoryUserRepository,
    Sha256PasswordHasher,
)
from presentation_api import build_controller


def main() -> None:
    """Wire adapters to the presentation controller and demo a request."""
    controller = build_controller(
        user_repository=InMemoryUserRepository(),
        password_hasher=Sha256PasswordHasher(),
        notifier=ConsoleRegistrationNotifier(),
    )

    first = controller.handle_register("ada@example.com", "s3cret")
    duplicate = controller.handle_register("ada@example.com", "s3cret")
    invalid = controller.handle_register("not-an-email", "s3cret")

    print(first)
    print(duplicate)
    print(invalid)


if __name__ == "__main__":
    main()