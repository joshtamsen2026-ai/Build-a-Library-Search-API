"""Application entry point. Run with: ``uvicorn app.main:app --reload``."""

from fastapi import FastAPI

from app.library import Library
from app.routers import books
from app.sample_data import AUTHORS, BOOKS


def create_app(*, library: Library | None = None) -> FastAPI:
    """Build the app with its router and the library it serves.

    A factory (rather than only a module-level app) lets tests serve their own
    small catalog.

    Args:
        library: The catalog to serve. Defaults to the sample books and authors.
    """
    app = FastAPI(
        title="Library Search API",
        version="1.0.0",
        summary="Look up, search, filter and sort books, and list books by author.",
        openapi_tags=[{"name": "books", "description": "Search the library's catalog."}],
    )
    app.state.library = library if library is not None else Library(BOOKS, AUTHORS)
    app.include_router(books.router, prefix="/books", tags=["books"])
    return app


app = create_app()
