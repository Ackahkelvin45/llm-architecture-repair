"""Composition root wiring the layers together and running a demo."""

from __future__ import annotations

from controller_lending import LendingController
from model_repository import InMemoryCatalogRepository
from model_services import LendingService
from view_console import ConsoleView


def build_controller() -> LendingController:
    """Construct a controller with its repository and service wired in."""
    repository = InMemoryCatalogRepository()
    service = LendingService(repository)
    return LendingController(service)


def main() -> None:
    """Run a small end-to-end demonstration of the lending feature."""
    controller = build_controller()
    view = ConsoleView()

    responses = [
        controller.create_book(
            {"book_id": "B1", "title": "Dune", "author": "Herbert"}
        ),
        controller.create_member({"member_id": "M1", "name": "Ada"}),
        controller.lend_book({"member_id": "M1", "book_id": "B1"}),
        controller.lend_book({"member_id": "M1", "book_id": "B1"}),
        controller.return_book({"book_id": "B1"}),
    ]

    for response in responses:
        print(view.render(response))


if __name__ == "__main__":
    main()