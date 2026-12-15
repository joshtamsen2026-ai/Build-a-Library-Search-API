"""Book endpoints. ``app.main`` mounts this router at ``/books``."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request, status

from app.library import Library
from app.schemas import Book, ErrorResponse, SortField

router = APIRouter()


def get_library(request: Request) -> Library:
    """Provide the library that ``create_app`` attached to the running app."""
    library: Library = request.app.state.library
    return library


LibraryDep = Annotated[Library, Depends(get_library)]


def _not_found_response(what: str) -> dict[int | str, dict[str, Any]]:
    """Document a 404 in the OpenAPI schema, so Swagger UI shows it."""
    return {
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse, "description": f"No {what} has this ID"}
    }


@router.get("/{book_id}", summary="Get a book", responses=_not_found_response("book"))
def get_book(
    book_id: Annotated[int, Path(ge=1, description="The book's ID.")],
    library: LibraryDep,
) -> Book:
    """Return one book by its ID."""
    book = library.get_book(book_id)
    if book is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=f"Book {book_id} not found")
    return book


@router.get("", summary="Search books")
def search_books(
    library: LibraryDep,
    genre: Annotated[
        str | None,
        Query(
            min_length=1,
            max_length=50,
            description="Only books in this genre. Case doesn't matter: "
            "`fantasy`, `Fantasy` and `FANTASY` all match.",
        ),
    ] = None,
    min_rating: Annotated[
        float,
        Query(
            ge=0.0,
            le=5.0,
            allow_inf_nan=False,
            description="Only books rated at least this, from 0.0 to 5.0.",
        ),
    ] = 0.0,
    sort_by: Annotated[
        SortField | None,
        Query(description="Sort ascending by this field. Leave out to keep ID order."),
    ] = None,
    limit: Annotated[
        int, Query(ge=1, le=100, description="The most books to return, from 1 to 100.")
    ] = 10,
) -> list[Book]:
    """Search the catalog. A book must match every filter given.

    Filtering and sorting happen before `limit`, so `sort_by=rating&limit=3`
    returns the three lowest-rated matches. Books that tie stay in ID order.
    """
    return library.search(genre=genre, min_rating=min_rating, sort_by=sort_by, limit=limit)


@router.get(
    "/authors/{author_id}/books",
    summary="List an author's books",
    responses=_not_found_response("author"),
)
def list_author_books(
    author_id: Annotated[int, Path(ge=1, description="The author's ID in the directory.")],
    library: LibraryDep,
) -> list[Book]:
    """Return all books by one author, in ID order.

    A known author with no books in the catalog gives an empty list; an
    unknown author ID gives a 404.
    """
    author = library.get_author(author_id)
    if author is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=f"Author {author_id} not found")
    return library.books_by(author)
