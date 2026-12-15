"""Application entry point and dependency-wiring convenience script.

This module acts as the composition root for a runnable demonstration. It
is the only place that knows about both the infrastructure adapter and the
presentation layer, satisfying the rule that presentation must not import
infrastructure.
"""

from infrastructure_store import InMemoryUserStore
from presentation_api import build_controller


def main() -> None:
    """Wire the layers together and run a small registration scenario."""
    store = InMemoryUserStore()
    controller = build_controller(store)

    print(controller.register_user({"email": "alice@example.com",
                                    "display_name": "Alice"}))
    print(controller.register_user({"email": "bob@example.com",
                                    "display_name": "Bob"}))
    # Duplicate email should be rejected by the application service.
    print(controller.register_user({"email": "alice@example.com",
                                    "display_name": "Alice II"}))
    # Invalid email should be rejected by the domain entity.
    print(controller.register_user({"email": "not-an-email",
                                    "display_name": "Carol"}))


if __name__ == "__main__":
    main()