"""The catalog of books and the author directory, with the lookups the API needs."""

from collections.abc import Callable, Iterable

from app.schemas import Author, Book, SortField

# What each ``SortField`` sorts by. Text ignores case, so "the Hobbit" and
# "The Hobbit" sort together.
_SORT_KEYS: dict[SortField, Callable[[Book], str | float]] = {
    SortField.TITLE: lambda book: book.title.casefold(),
    SortField.AUTHOR: lambda book: book.author.casefold(),
    SortField.RATING: lambda book: book.rating,
    SortField.YEAR: lambda book: book.year,
}


class Library:
    """A read-only, in-memory catalog of books and the authors who wrote them.

    Nothing changes the data after it is loaded, so one instance can serve
    concurrent requests without locking.
    """

    def __init__(self, books: Iterable[Book], authors: Iterable[Author]) -> None:
        """Load and check the data.

        Raises:
            ValueError: Two books or two authors share an ID, or a book's author
                is missing from the author directory.
        """
        self._books = tuple(sorted(books, key=lambda book: book.id))
        self._books_by_id = {book.id: book for book in self._books}
        authors = tuple(authors)
        self._authors_by_id = {author.id: author for author in authors}

        if len(self._books_by_id) != len(self._books):
            raise ValueError("Two books share an ID.")
        if len(self._authors_by_id) != len(authors):
            raise ValueError("Two authors share an ID.")
        known_names = {author.name for author in authors}
        for book in self._books:
            if book.author not in known_names:
                raise ValueError(
                    f"Book {book.id}'s author {book.author!r} is not in the author directory."
                )

    def get_book(self, book_id: int) -> Book | None:
        """Return the book with this ID, or ``None`` if there isn't one."""
        return self._books_by_id.get(book_id)

    def get_author(self, author_id: int) -> Author | None:
        """Return the author with this ID, or ``None`` if there isn't one."""
        return self._authors_by_id.get(author_id)

    def search(
        self,
        *,
        genre: str | None = None,
        min_rating: float = 0.0,
        sort_by: SortField | None = None,
        limit: int = 10,
    ) -> list[Book]:
        """Return up to ``limit`` books that match every filter given.

        Args:
            genre: Only books in this genre, ignoring case and surrounding spaces.
            min_rating: Only books rated at least this.
            sort_by: Sort ascending by this field. Books that tie stay in ID
                order, as do all results when this is ``None``.
            limit: The most books to return, counted after sorting.
        """
        results = [book for book in self._books if book.rating >= min_rating]
        if genre is not None:
            wanted = genre.strip().casefold()
            results = [book for book in results if book.genre.casefold() == wanted]
        if sort_by is not None:
            results.sort(key=_SORT_KEYS[sort_by])  # A stable sort: ties keep ID order.
        return results[:limit]

    def books_by(self, author: Author) -> list[Book]:
        """Return all of the author's books, in ID order."""
        return [book for book in self._books if book.author == author.name]
