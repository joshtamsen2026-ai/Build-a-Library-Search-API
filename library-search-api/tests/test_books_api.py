"""Endpoint tests, run against the sample catalog in ``app.sample_data``."""

from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.sample_data import AUTHORS, BOOKS
from app.schemas import Author, SortField

BOOKS_URL = "/books"


def book_ids(client: TestClient, url: str = BOOKS_URL, **params: Any) -> list[int]:
    """GET a list of books and return their IDs, in order."""
    response = client.get(url, params=params)
    assert response.status_code == 200, response.text
    return [book["id"] for book in response.json()]


def only_error(response: Any) -> dict[str, Any]:
    """The single validation error in a 422 response."""
    assert response.status_code == 422, response.text
    errors: list[dict[str, Any]] = response.json()["detail"]
    assert len(errors) == 1, errors
    return errors[0]


# --- GET /books/{book_id} ---------------------------------------------------


def test_get_book_returns_all_its_fields(client: TestClient) -> None:
    response = client.get("/books/1")

    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "title": "The Hobbit",
        "author": "J.R.R. Tolkien",
        "genre": "Fantasy",
        "rating": 4.6,
        "year": 1937,
        "available": True,
    }


def test_get_unknown_book_returns_404(client: TestClient) -> None:
    response = client.get("/books/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Book 999 not found"}


@pytest.mark.parametrize("book_id", ["0", "-1", "abc", "1.5"])
def test_get_book_rejects_an_id_that_is_not_a_positive_integer(
    client: TestClient, book_id: str
) -> None:
    error = only_error(client.get(f"/books/{book_id}"))

    assert error["loc"] == ["path", "book_id"]


# --- GET /books: defaults, genre, min_rating --------------------------------


def test_search_defaults_to_the_first_10_books_in_id_order(client: TestClient) -> None:
    assert book_ids(client) == list(range(1, 11))


@pytest.mark.parametrize("genre", ["fantasy", "FANTASY", "Fantasy", "  fAnTaSy  "])
def test_genre_matches_ignoring_case_and_surrounding_spaces(client: TestClient, genre: str) -> None:
    assert book_ids(client, genre=genre) == [1, 2, 11]


def test_genre_can_be_more_than_one_word(client: TestClient) -> None:
    assert book_ids(client, genre="science fiction") == [3, 4, 12]


def test_unknown_genre_returns_an_empty_list(client: TestClient) -> None:
    assert book_ids(client, genre="Poetry") == []


def test_empty_genre_is_rejected(client: TestClient) -> None:
    error = only_error(client.get(BOOKS_URL, params={"genre": ""}))

    assert error["loc"] == ["query", "genre"]


def test_min_rating_keeps_books_rated_at_least_that(client: TestClient) -> None:
    assert book_ids(client, min_rating=4.3) == [1, 2, 3, 8, 9]


@pytest.mark.parametrize(("min_rating", "expected"), [("0.0", 10), ("5.0", 0)])
def test_min_rating_accepts_both_ends_of_its_range(
    client: TestClient, min_rating: str, expected: int
) -> None:
    assert len(book_ids(client, min_rating=min_rating)) == expected


@pytest.mark.parametrize(
    ("min_rating", "message"),
    [
        ("-0.1", "Input should be greater than or equal to 0"),
        ("5.1", "Input should be less than or equal to 5"),
        ("nan", "Input should be a finite number"),
        ("inf", "Input should be a finite number"),
        ("high", "Input should be a valid number, unable to parse string as a number"),
    ],
)
def test_out_of_range_min_rating_is_rejected(
    client: TestClient, min_rating: str, message: str
) -> None:
    error = only_error(client.get(BOOKS_URL, params={"min_rating": min_rating}))

    assert error["loc"] == ["query", "min_rating"]
    assert error["msg"] == message


# --- GET /books: sort_by and limit ------------------------------------------


@pytest.mark.parametrize(
    ("sort_by", "expected"),
    [
        (SortField.TITLE, [11, 8, 6, 3, 4, 10, 7, 5, 9, 2, 1, 12]),
        (SortField.AUTHOR, [7, 8, 3, 4, 5, 6, 1, 2, 9, 10, 11, 12]),
        (SortField.RATING, [10, 4, 6, 11, 7, 12, 5, 3, 9, 8, 2, 1]),
        (SortField.YEAR, [9, 10, 7, 1, 8, 6, 5, 2, 3, 11, 4, 12]),
    ],
)
def test_sort_by_sorts_ascending_and_keeps_ties_in_id_order(
    client: TestClient, sort_by: SortField, expected: list[int]
) -> None:
    assert book_ids(client, sort_by=sort_by.value, limit=100) == expected


@pytest.mark.parametrize("sort_by", ["price", "TITLE", "", "rating,year"])
def test_invalid_sort_by_is_rejected_with_the_valid_choices(
    client: TestClient, sort_by: str
) -> None:
    error = only_error(client.get(BOOKS_URL, params={"sort_by": sort_by}))

    assert error["loc"] == ["query", "sort_by"]
    assert error["msg"] == "Input should be 'title', 'author', 'rating' or 'year'"


@pytest.mark.parametrize(("limit", "expected"), [("1", [1]), ("100", list(range(1, 13)))])
def test_limit_accepts_both_ends_of_its_range(
    client: TestClient, limit: str, expected: list[int]
) -> None:
    assert book_ids(client, limit=limit) == expected


@pytest.mark.parametrize("limit", ["0", "101", "-5", "ten"])
def test_out_of_range_limit_is_rejected(client: TestClient, limit: str) -> None:
    error = only_error(client.get(BOOKS_URL, params={"limit": limit}))

    assert error["loc"] == ["query", "limit"]


def test_filters_sort_and_limit_combine(client: TestClient) -> None:
    # Science fiction rated 4.0+ is Dune (4.3) and The Left Hand of Darkness
    # (4.1); sorted by rating, the lower-rated one comes first.
    ids = book_ids(client, genre="Science Fiction", min_rating=4.0, sort_by="rating", limit=1)

    assert ids == [12]


# --- GET /books/authors/{author_id}/books -----------------------------------


def test_author_books_lists_that_authors_books(client: TestClient) -> None:
    response = client.get("/books/authors/1/books")

    assert response.status_code == 200
    assert [(book["id"], book["author"]) for book in response.json()] == [
        (1, "J.R.R. Tolkien"),
        (2, "J.R.R. Tolkien"),
    ]


@pytest.mark.parametrize("author", AUTHORS, ids=lambda author: author.name)
def test_author_books_matches_the_catalog_for_every_author(
    client: TestClient, author: Author
) -> None:
    expected = [book.id for book in BOOKS if book.author == author.name]

    assert book_ids(client, f"/books/authors/{author.id}/books") == expected


def test_known_author_with_no_books_returns_an_empty_list(client: TestClient) -> None:
    assert book_ids(client, "/books/authors/7/books") == []


def test_unknown_author_returns_404(client: TestClient) -> None:
    response = client.get("/books/authors/999/books")

    assert response.status_code == 404
    assert response.json() == {"detail": "Author 999 not found"}


@pytest.mark.parametrize("author_id", ["0", "abc"])
def test_author_id_must_be_a_positive_integer(client: TestClient, author_id: str) -> None:
    error = only_error(client.get(f"/books/authors/{author_id}/books"))

    assert error["loc"] == ["path", "author_id"]


# --- OpenAPI (Swagger UI) ---------------------------------------------------


def test_openapi_lists_the_sort_by_choices(client: TestClient) -> None:
    schemas = client.get("/openapi.json").json()["components"]["schemas"]

    assert schemas["SortField"]["enum"] == ["title", "author", "rating", "year"]


def test_openapi_documents_both_404s(client: TestClient) -> None:
    paths = client.get("/openapi.json").json()["paths"]

    assert "404" in paths["/books/{book_id}"]["get"]["responses"]
    assert "404" in paths["/books/authors/{author_id}/books"]["get"]["responses"]


def test_all_three_endpoints_are_tagged_books(client: TestClient) -> None:
    paths = client.get("/openapi.json").json()["paths"]

    assert set(paths) == {"/books", "/books/{book_id}", "/books/authors/{author_id}/books"}
    assert all(
        operation["tags"] == ["books"] for item in paths.values() for operation in item.values()
    )
