"""HTTP-style controllers that translate requests into service calls.

Controllers depend on the model services but know nothing about how results
are rendered; the view receives plain dictionaries.
"""

from __future__ import annotations

from datetime import date

from model_services import LendingService


class LendingController:
    """Coordinates lending requests and shapes plain response data."""

    def __init__(self, service: LendingService) -> None:
        self._service = service

    def create_book(self, payload: dict) -> dict:
        """Handle a book registration request."""
        try:
            book = self._service.register_book(
                book_id=payload["book_id"],
                title=payload["title"],
                author=payload.get("author", "unknown"),
            )
        except (KeyError, ValueError) as exc:
            return {"status": "error", "message": str(exc)}
        return {
            "status": "ok",
            "book": {
                "book_id": book.book_id,
                "title": book.title,
                "author": book.author,
            },
        }

    def create_member(self, payload: dict) -> dict:
        """Handle a member registration request."""
        try:
            member = self._service.register_member(
                member_id=payload["member_id"],
                name=payload["name"],
            )
        except (KeyError, ValueError) as exc:
            return {"status": "error", "message": str(exc)}
        return {
            "status": "ok",
            "member": {
                "member_id": member.member_id,
                "name": member.name,
                "active": member.active,
            },
        }

    def lend_book(self, payload: dict) -> dict:
        """Handle a book lending request."""
        loaned_on = payload.get("loaned_on")
        if isinstance(loaned_on, str):
            loaned_on = date.fromisoformat(loaned_on)
        try:
            loan = self._service.lend_book(
                member_id=payload["member_id"],
                book_id=payload["book_id"],
                loaned_on=loaned_on,
            )
        except (KeyError, ValueError, LookupError) as exc:
            return {"status": "error", "message": str(exc)}
        return {
            "status": "ok",
            "loan": {
                "loan_id": loan.loan_id,
                "member_id": loan.member_id,
                "book_id": loan.book_id,
                "loaned_on": loan.loaned_on.isoformat(),
                "due_on": loan.due_on.isoformat(),
            },
        }

    def return_book(self, payload: dict) -> dict:
        """Handle a book return request."""
        try:
            book = self._service.return_book(book_id=payload["book_id"])
        except (KeyError, ValueError, LookupError) as exc:
            return {"status": "error", "message": str(exc)}
        return {
            "status": "ok",
            "book": {"book_id": book.book_id, "on_loan": book.on_loan},
        }