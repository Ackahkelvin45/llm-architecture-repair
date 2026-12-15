"""Composition root: wires core, ports, and adapters together."""

from __future__ import annotations

from core_entity import OrderService
from adapters_application import OrderApplicationAdapter
from adapters_store import InMemoryOrderStore
from adapters_notifier import ConsoleNotifier


def build_application() -> OrderApplicationAdapter:
    """Factory that assembles the hexagon's concrete collaborators."""
    service = OrderService()
    repository = InMemoryOrderStore()
    notifier = ConsoleNotifier()
    return OrderApplicationAdapter(
        service=service,
        repository=repository,
        notifier=notifier,
    )


if __name__ == "__main__":
    app = build_application()
    print(app.place_order("o-1", "c-42", 1999))
    print(app.get_order("o-1"))
    print(app.cancel_order("o-1", "c-42"))