"""Controller translating requests into service calls and responses."""


class LibraryController:
    """Handles request-shaped dictionaries and returns response dictionaries.

    The controller contains no business rules; it validates that a request
    has an action, dispatches to the LibraryService and normalises errors.
    """

    def __init__(self, service):
        """Accept a LibraryService used for all operations."""
        self._service = service

    def handle(self, request):
        """Dispatch a request dict and return a status/payload dict."""
        action = request.get("action")
        payload = request.get("payload", {})
        try:
            if action == "add_book":
                data = self._service.add_book(
                    payload.get("book_id"),
                    payload.get("title"),
                    payload.get("author", "Unknown"),
                    payload.get("copies_total", 1),
                )
                return {"status": 201, "body": data}
            if action == "list_books":
                return {"status": 200, "body": self._service.list_books()}
            if action == "borrow_book":
                data = self._service.borrow_book(
                    payload.get("book_id"), payload.get("member")
                )
                return {"status": 200, "body": data}
            if action == "return_book":
                data = self._service.return_book(payload.get("loan_id"))
                return {"status": 200, "body": data}
            if action == "list_loans":
                return {"status": 200, "body": self._service.list_loans()}
            return {"status": 400, "error": "Unknown action"}
        except LookupError as exc:
            return {"status": 404, "error": str(exc)}
        except (ValueError, TypeError) as exc:
            return {"status": 400, "error": str(exc)}