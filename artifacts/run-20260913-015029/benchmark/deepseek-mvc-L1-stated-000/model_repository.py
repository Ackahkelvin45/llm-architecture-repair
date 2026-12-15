"""Persistence boundaries for the library lending model.

Repositories deal only in model entities and import no controller or view
code. The in-memory implementation is provided for a runnable example.
"""

from __future__ import annotations

from model_entities import Book, Loan, Member


class CatalogRepository:
    """Abstract persistence port for the lending catalog."""

    def save_book(self, book: Book) -> None:
        """Persist a book entity."""
        raise NotImplementedError

    def save_member(self, member: Member) -> None:
        """Persist a member entity."""
        raise NotImplementedError

    def save_loan(self, loan: Loan) -> None:
        """Persist a loan entity."""
        raise NotImplementedError

    def find_book(self, book_id: str) -> Book:
        """Load a book entity by id."""
        raise NotImplementedError

    def find_member(self, member_id: str) -> Member:
        """Load a member entity by id."""
        raise NotImplementedError


class InMemoryCatalogRepository(CatalogRepository):
    """A dictionary backed implementation of the catalog repository."""

    def __init__(self) -> None:
        self._books: dict[str, Book] = {}
        self._members: dict[str, Member] = {}
        self._loans: dict[str, Loan] = {}

    def save_book(self, book: Book) -> None:
        """Persist a book entity in memory."""
        self._books[book.book_id] = book

    def save_member(self, member: Member) -> None:
        """Persist a member entity in memory."""
        self._members[member.member_id] = member

    def save_loan(self, loan: Loan) -> None:
        """Persist a loan entity in memory."""
        self._loans[loan.loan_id] = loan

    def find_book(self, book_id: str) -> Book:
        """Load a book entity by id."""
        return self._books[book_id]

    def find_member(self, member_id: str) -> Member:
        """Load a member entity by id."""
        return self._members[member_id]

    def all_loans(self) -> list[Loan]:
        """Return every loan currently recorded."""
        return list(self._loans.values())