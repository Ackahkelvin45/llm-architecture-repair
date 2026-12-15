"""Business logic coordinating the store and domain models."""

from model_book import Book, Loan
from model_store import BookStore


class LibraryService:
    """Provides library operations over the underlying store.

    This class holds all business rules for adding books and lending them
    out; the controller simply delegates HTTP-style requests to it.
    """

    def __init__(self, store):
        """Accept a BookStore used for persistence."""
        self._store = store
        self._loan_counter = 0

    def add_book(self, book_id, title, author, copies_total=1):
        """Validate input and persist a new book."""
        if not book_id or not title:
            raise ValueError("book_id and title are required")
        if self._store.get_book(book_id) is not None:
            raise ValueError("A book with that id already exists")
        book = Book(book_id, title, author, int(copies_total))
        self._store.save_book(book)
        return book.to_dict()

    def list_books(self):
        """Return every book as a serialisable dictionary."""
        return [book.to_dict() for book in self._store.list_books()]

    def borrow_book(self, book_id, member):
        """Borrow an available copy for a named member."""
        book = self._store.get_book(book_id)
        if book is None:
            raise LookupError("Unknown book")
        if not member:
            raise ValueError("member is required")
        book.borrow_copy()
        self._loan_counter += 1
        loan = Loan(self._loan_counter, book_id, member)
        self._store.save_loan(loan)
        return loan.to_dict()

    def return_book(self, loan_id):
        """Return a borrowed copy identified by its loan id."""
        loan = None
        for candidate in self._store.list_loans():
            if candidate.loan_id == loan_id:
                loan = candidate
                break
        if loan is None:
            raise LookupError("Unknown loan")
        book = self._store.get_book(loan.book_id)
        book.return_copy()
        return book.to_dict()

    def list_loans(self):
        """Return every active loan as a dictionary."""
        return [loan.to_dict() for loan in self._store.list_loans()]