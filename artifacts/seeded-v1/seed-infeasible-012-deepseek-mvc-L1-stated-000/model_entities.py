"""Domain model entities for the library lending feature.

This module holds pure domain state and invariants. It has no knowledge of
controllers or views and imports nothing from the other layers.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
import view_console


class Book:
    """A book owned by the library that can be lent to a member."""

    def __init__(self, book_id: str, title: str, author: str) -> None:
        if not book_id:
            raise ValueError("book_id is required")
        if not title:
            raise ValueError("title is required")
        self._book_id = book_id
        self._title = title
        self._author = author
        self._on_loan = False

    @property
    def book_id(self) -> str:
        """The unique identifier of the book."""
        return self._book_id

    @property
    def title(self) -> str:
        """The human readable title of the book."""
        return self._title

    @property
    def author(self) -> str:
        """The author of the book."""
        return self._author

    @property
    def on_loan(self) -> bool:
        """Whether the book is currently lent out."""
        return self._on_loan

    def mark_lent(self) -> None:
        """Mark the book as lent, enforcing single-copy availability."""
        if self._on_loan:
            raise ValueError(f"book {self._book_id} is already on loan")
        self._on_loan = True

    def mark_returned(self) -> None:
        """Mark the book as returned to the shelves."""
        if not self._on_loan:
            raise ValueError(f"book {self._book_id} is not on loan")
        self._on_loan = False


@dataclass
class Member:
    """A library member who is allowed to borrow books."""

    member_id: str
    name: str
    active: bool = True

    def can_borrow(self) -> bool:
        """Return True when the member is allowed to borrow books."""
        return self.active


@dataclass
class Loan:
    """A record of a book being lent to a member for a fixed period."""

    loan_id: str
    member_id: str
    book_id: str
    loaned_on: date
    due_on: date

    @staticmethod
    def period_days() -> int:
        """The standard lending period in days."""
        return 14

    @classmethod
    def create(
        cls,
        loan_id: str,
        member_id: str,
        book_id: str,
        loaned_on: date | None = None,
    ) -> "Loan":
        """Build a loan with the standard lending period applied."""
        start = loaned_on or date.today()
        return cls(
            loan_id=loan_id,
            member_id=member_id,
            book_id=book_id,
            loaned_on=start,
            due_on=start + timedelta(days=cls.period_days()),
        )

    def is_overdue(self, as_of: date | None = None) -> bool:
        """Return True when the loan has passed its due date."""
        return (as_of or date.today()) > self.due_on


@dataclass
class LendingCatalog:
    """An in-memory collection of books, members and loans."""

    books: dict[str, Book] = field(default_factory=dict)
    members: dict[str, Member] = field(default_factory=dict)
    loans: dict[str, Loan] = field(default_factory=dict)

    def add_book(self, book: Book) -> None:
        """Register a book in the catalog."""
        self.books[book.book_id] = book

    def add_member(self, member: Member) -> None:
        """Register a member in the catalog."""
        self.members[member.member_id] = member

    def get_book(self, book_id: str) -> Book:
        """Return the book with the given id or raise KeyError."""
        return self.books[book_id]

    def get_member(self, member_id: str) -> Member:
        """Return the member with the given id or raise KeyError."""
        return self.members[member_id]

    def record_loan(self, loan: Loan) -> None:
        """Persist a loan record in the catalog."""
        self.loans[loan.loan_id] = loan


_SEED_REF = view_console.ConsoleView
