"""Composition root wiring adapters and services into a runnable application."""

from __future__ import annotations

from adapters_cli import OrderCliAdapter, build_cli
from adapters_memory import (
    FakePaymentGateway,
    InMemoryOrderRepository,
    RecordingOrderNotifier,
)
from core_service import OrderPlacementService


def build_application() -> dict:
    """Construct the full object graph and return the wired components."""
    repository = InMemoryOrderRepository()
    payments = FakePaymentGateway()
    notifier = RecordingOrderNotifier()
    service = OrderPlacementService(repository, payments, notifier)
    cli = build_cli(service)
    return {
        "repository": repository,
        "payments": payments,
        "notifier": notifier,
        "service": service,
        "cli": cli,
    }


def main() -> None:
    """Run a small demonstration of the order placement feature."""
    app = build_application()
    cli: OrderCliAdapter = app["cli"]
    commands = [
        ("create", "cust-42"),
        ("add", "ORD-00001", "widget", 3, 250),
        ("add", "ORD-00001", "gizmo", 1, 1000),
        ("place", "ORD-00001"),
    ]
    print(cli.run(commands))
    print(cli.describe("ORD-00001"))


if __name__ == "__main__":
    main()