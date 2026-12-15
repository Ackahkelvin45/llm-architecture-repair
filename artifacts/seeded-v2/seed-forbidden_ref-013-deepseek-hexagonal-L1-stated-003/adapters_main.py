"""Entry point exercising the running application."""

from adapters_wiring import build_application


def main() -> None:
    """Run a short scripted scenario against the wired application."""
    app = build_application()
    api = app["api"]

    print(api.handle_register({"email": "Alice@Example.com", "password": "supersecret"}))
    print(api.handle_register({"email": "alice@example.com", "password": "supersecret"}))
    print(api.handle_register({"email": "bob@example.com", "password": "short"}))
    print(api.handle_register({"email": "bob@example.com", "password": "longenough"}))
    print("Notifications:", app["notifier"].sent)


if __name__ == "__main__":
    main()