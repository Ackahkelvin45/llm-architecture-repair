"""Composition root wiring store, service, controller and view together."""

from model_store import BookStore
from controller_service import LibraryService
from controller_api import LibraryController
from view_console import ConsoleView


def build_application():
    """Construct and return the wired application objects."""
    store = BookStore()
    service = LibraryService(store)
    controller = LibraryController(service)
    view = ConsoleView()
    return controller, view


def main():
    """Run a small demonstration through the controller and view."""
    controller, view = build_application()
    requests = [
        {"action": "add_book", "payload": {"book_id": "b1", "title": "Dune", "author": "Herbert", "copies_total": 2}},
        {"action": "add_book", "payload": {"book_id": "b2", "title": "Neuromancer", "author": "Gibson"}},
        {"action": "list_books"},
        {"action": "borrow_book", "payload": {"book_id": "b1", "member": "Ada"}},
        {"action": "borrow_book", "payload": {"book_id": "b1", "member": "Alan"}},
        {"action": "borrow_book", "payload": {"book_id": "b1", "member": "Grace"}},
        {"action": "list_loans"},
        {"action": "return_book", "payload": {"loan_id": 1}},
        {"action": "list_books"},
    ]
    for request in requests:
        response = controller.handle(request)
        print(view.render(response))
        print("-" * 40)


if __name__ == "__main__":
    main()