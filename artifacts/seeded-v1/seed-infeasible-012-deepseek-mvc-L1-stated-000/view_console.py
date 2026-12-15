"""Presentation helpers that render controller responses for a console.

The view receives plain dictionaries only; it never imports model code.
"""

from __future__ import annotations


class ConsoleView:
    """Renders controller response dictionaries as human readable text."""

    def render(self, response: dict) -> str:
        """Render any controller response into a printable string."""
        if response.get("status") != "ok":
            return f"ERROR: {response.get('message', 'unknown error')}"

        if "book" in response:
            return self._render_book(response["book"])
        if "member" in response:
            return self._render_member(response["member"])
        if "loan" in response:
            return self._render_loan(response["loan"])
        return "OK"

    def _render_book(self, book: dict) -> str:
        state = "on loan" if book.get("on_loan") else "available"
        return f"BOOK {book['book_id']}: '{book['title']}' by {book['author']} ({state})"

    def _render_member(self, member: dict) -> str:
        status = "active" if member.get("active") else "inactive"
        return f"MEMBER {member['member_id']}: {member['name']} ({status})"

    def _render_loan(self, loan: dict) -> str:
        return (
            f"LOAN {loan['loan_id']}: book {loan['book_id']} to member "
            f"{loan['member_id']}, due {loan['due_on']}"
        )