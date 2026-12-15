"""Unit tests for ``Library``, mostly with small catalogs built for each test."""

import pytest

from app.library import Library
from app.sample_data import AUTHORS, BOOKS
from app.schemas import Author, Book, SortField

ANN = Author(id=1, name="Ann Writer")


def make_book(
    book_id: int,
    title: str = "A Title",
    *,
    author: str = ANN.name,
    genre: str = "Fantasy",
    rating: float = 4.0,
) -> Book:
    return Book(
        id=book_id,
        title=title,
        author=author,
        genre=genre,
        rating=rating,
        year=2000,
        available=True,
    )


def test_sample_catalog_has_at_least_10_books_numbered_from_1() -> None:
    assert len(BOOKS) >= 10
    assert [book.id for book in BOOKS] == list(range(1, len(BOOKS) + 1))


def test_sample_catalog_passes_the_library_checks() -> None:
    library = Library(BOOKS, AUTHORS)

    assert library.get_book(1) == BOOKS[0]


def test_two_books_with_one_id_are_rejected() -> None:
    with pytest.raises(ValueError, match="Two books share an ID"):
        Library([make_book(1), make_book(1)], [ANN])


def test_two_authors_with_one_id_are_rejected() -> None:
    with pytest.raises(ValueError, match="Two authors share an ID"):
        Library([], [ANN, Author(id=1, name="Bo Penn")])


def test_a_book_whose_author_is_not_in_the_directory_is_rejected() -> None:
    with pytest.raises(ValueError, match="'Nobody' is not in the author directory"):
        Library([make_book(1, author="Nobody")], [ANN])


def test_books_are_kept_in_id_order_whatever_order_they_arrive_in() -> None:
    library = Library([make_book(3), make_book(1), make_book(2)], [ANN])

    assert [book.id for book in library.search()] == [1, 2, 3]


def test_lookups_return_none_for_unknown_ids() -> None:
    library = Library([make_book(1)], [ANN])

    assert library.get_book(2) is None
    assert library.get_author(2) is None


def test_title_sort_ignores_case() -> None:
    library = Library(
        [make_book(1, "banana"), make_book(2, "Cherry"), make_book(3, "apple")], [ANN]
    )

    titles = [book.title for book in library.search(sort_by=SortField.TITLE)]

    assert titles == ["apple", "banana", "Cherry"]


def test_limit_counts_after_sorting() -> None:
    library = Library(
        [make_book(1, rating=5.0), make_book(2, rating=1.0), make_book(3, rating=3.0)], [ANN]
    )

    lowest_two = library.search(sort_by=SortField.RATING, limit=2)

    assert [book.id for book in lowest_two] == [2, 3]


def test_books_by_returns_only_that_authors_books() -> None:
    bo = Author(id=2, name="Bo Penn")
    library = Library([make_book(1), make_book(2, author=bo.name), make_book(3)], [ANN, bo])

    assert [book.id for book in library.books_by(ANN)] == [1, 3]
    assert [book.id for book in library.books_by(bo)] == [2]
