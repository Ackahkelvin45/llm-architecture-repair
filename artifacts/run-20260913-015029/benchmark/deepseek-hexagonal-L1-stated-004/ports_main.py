"""Entry point demonstrating the wired hexagonal application."""

from ports_wiring import build_api


def main() -> None:
    """Run a small demonstration of the place-order use case."""
    api = build_api()

    print(api.handle({
        "action": "place_order",
        "customer": "alice",
        "items": [("widget", 2, 9.99), ("gadget", 1, 24.5)],
    }))

    print(api.handle({
        "action": "place_order",
        "customer": "bob",
        "items": [("sprocket", 3, 4.0)],
    }))

    print(api.handle({"action": "list_orders"}))


if __name__ == "__main__":
    main()