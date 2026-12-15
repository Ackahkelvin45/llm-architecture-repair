"""Business services for the library lending feature.

Services orchestrate the model and the repository; they never touch the
controller or the view layer.
"""

from __future__ import annotations

from datetime import date
from uuid import uuid4

from model_entities import Book, Loan, Member
from model_repository import CatalogRepository


class LendingService:
    """Encapsulates the rules for lending books to library members."""

    def __init__(self, repository: CatalogRepository) -> None:
        self._repository = repository

    def register_book(self, book_id: str, title: str, author: str) -> Book:
        """Create and persist a new book, returning the entity."""
        book = Book(book_id=book_id, title=title, author=author)
        self._repository.save_book(book)
        return book

    def register_member(self, member_id: str, name: str) -> Member:
        """Create and persist a new active member, returning the entity."""
        member = Member(member_id=member_id, name=name, active=True)
        self._repository.save_member(member)
        return member

    def lend_book(
        self,
        member_id: str,
        book_id: str,
        loaned_on: date | None = None,
    ) -> Loan:
        """Lend a book to a member following all lending rules.

        Raises ValueError when the member may not borrow or the book is
        already on loan, and LookupError when either entity is missing.
        """
        try:
            member = self._repository.find_member(member_id)
        except KeyError as exc:
            raise LookupError(f"unknown member {member_id}") from exc

        try:
            book = self._repository.find_book(book_id)
        except KeyError as exc:
            raise LookupError(f"unknown book {book_id}") from exc

        if not member.can_borrow():
            raise ValueError(f"member {member_id} is not allowed to borrow")

        book.mark_lent()

        loan = Loan.create(
            loan_id=str(uuid4()),
            member_id=member.member_id,
            book_id=book.book_id,
            loaned_on=loaned_on,
        )
        self._repository.save_loan(loan)
        return loan

    def return_book(self, book_id: str) -> Book:
        """Return a lent book to the shelves."""
        try:
            book = self._repository.find_book(book_id)
        except KeyError as exc:
            raise LookupError(f"unknown book {book_id}") from exc

        book.mark_returned()
        self._repository.save_book(book)
        return book