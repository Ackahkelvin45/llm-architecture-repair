"""In-memory store acting as the persistence boundary for the model."""


class BookStore:
    """Stores books and loans in memory."""

    def __init__(self):
        """Initialise empty book and loan collections."""
        self._books = {}
        self._loans = {}

    def save_book(self, book):
        """Persist or replace a book by its identifier."""
        self._books[book.book_id] = book

    def get_book(self, book_id):
        """Retrieve a book by identifier or None if absent."""
        return self._books.get(book_id)

    def list_books(self):
        """Return all stored books."""
        return list(self._books.values())

    def save_loan(self, loan):
        """Persist or replace a loan by its identifier."""
        self._loans[loan.loan_id] = loan

    def list_loans(self):
        """Return all stored loans."""
        return list(self._loans.values())