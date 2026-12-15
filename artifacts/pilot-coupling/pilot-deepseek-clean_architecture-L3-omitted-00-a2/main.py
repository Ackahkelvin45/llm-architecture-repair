"""Entry point demonstrating the registration feature end to end."""

from composition_root import build_application


def main() -> None:
    """Run a small demonstration of user registration."""
    controller = build_application()

    print(controller.register_user({
        "username": "alice",
        "email": "alice@example.com",
        "password": "secret123",
    }))
    print(controller.register_user({
        "username": "alice",
        "email": "other@example.com",
        "password": "secret123",
    }))
    print(controller.register_user({
        "username": "bob",
        "email": "bad-email",
        "password": "secret123",
    }))


if __name__ == "__main__":
    main()