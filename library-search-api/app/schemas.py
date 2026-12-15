"""Response models and the ``SortField`` choices for the Library Search API.

The models are frozen: the catalog is read-only, so nothing should be able to
change a book or author after it is created.
"""

from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class SortField(StrEnum):
    """The fields ``GET /books`` can sort by."""

    TITLE = "title"
    AUTHOR = "author"
    RATING = "rating"
    YEAR = "year"


class Book(BaseModel):
    """A book in the catalog."""

    model_config = ConfigDict(
        frozen=True,
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "title": "The Hobbit",
                    "author": "J.R.R. Tolkien",
                    "genre": "Fantasy",
                    "rating": 4.6,
                    "year": 1937,
                    "available": True,
                }
            ]
        },
    )

    id: Annotated[int, Field(ge=1, description="Unique book ID.")]
    title: Annotated[str, Field(min_length=1)]
    author: Annotated[str, Field(min_length=1, description="Name, as in the author directory.")]
    genre: Annotated[str, Field(min_length=1)]
    rating: Annotated[float, Field(ge=0.0, le=5.0, description="Average rating, 0.0 to 5.0.")]
    year: Annotated[int, Field(description="Year of first publication.")]
    available: Annotated[bool, Field(description="Whether a copy can be borrowed now.")]


class Author(BaseModel):
    """An entry in the author directory."""

    model_config = ConfigDict(frozen=True)

    id: Annotated[int, Field(ge=1)]
    name: Annotated[str, Field(min_length=1)]


class ErrorResponse(BaseModel):
    """The body of a 404 response."""

    detail: str
