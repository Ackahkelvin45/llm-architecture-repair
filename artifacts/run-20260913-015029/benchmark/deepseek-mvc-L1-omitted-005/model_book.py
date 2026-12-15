"""Domain model for the book lending feature."""


class Book:
    """Represents a book that can be borrowed from the library."""

    def __init__(self, book_id, title, author, copies_total=1):
        """Create a book with the given identity and stock of copies."""
        if copies_total < 1:
            raise ValueError("copies_total must be at least 1")
        self.book_id = book_id
        self.title = title
        self.author = author
        self.copies_total = copies_total
        self.copies_available = copies_total

    def borrow_copy(self):
        """Decrement available copies, raising if none remain."""
        if self.copies_available <= 0:
            raise ValueError("No copies available")
        self.copies_available -= 1

    def return_copy(self):
        """Increment available copies up to the total stock."""
        if self.copies_available >= self.copies_total:
            raise ValueError("All copies already returned")
        self.copies_available += 1

    def to_dict(self):
        """Return a serialisable view of the book."""
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "copies_total": self.copies_total,
            "copies_available": self.copies_available,
        }


class Loan:
    """Records which book a member borrowed."""

    def __init__(self, loan_id, book_id, member):
        """Record a loan against a book and member name."""
        self.loan_id = loan_id
        self.book_id = book_id
        self.member = member

    def to_dict(self):
        """Return a serialisable view of the loan."""
        return {
            "loan_id": self.loan_id,
            "book_id": self.book_id,
            "member": self.member,
        }