"""The catalog the API serves: 12 books and the directory of their authors.

Titles, authors, genres and publication years are real; ratings and
availability are made up for the exercise. Octavia E. Butler is in the
directory with no books in the catalog, to show that a known author with no
books gives an empty list, while an unknown author gives a 404.

Each entry is a validated model, so a bad entry fails as soon as this module is
imported, and ``Library`` then checks the data fits together.
"""

from app.schemas import Author, Book

AUTHORS: tuple[Author, ...] = (
    Author(id=1, name="J.R.R. Tolkien"),
    Author(id=2, name="Frank Herbert"),
    Author(id=3, name="George Orwell"),
    Author(id=4, name="Agatha Christie"),
    Author(id=5, name="Jane Austen"),
    Author(id=6, name="Ursula K. Le Guin"),
    Author(id=7, name="Octavia E. Butler"),
)

BOOKS: tuple[Book, ...] = (
    Book(
        id=1,
        title="The Hobbit",
        author="J.R.R. Tolkien",
        genre="Fantasy",
        rating=4.6,
        year=1937,
        available=True,
    ),
    Book(
        id=2,
        title="The Fellowship of the Ring",
        author="J.R.R. Tolkien",
        genre="Fantasy",
        rating=4.5,
        year=1954,
        available=False,
    ),
    Book(
        id=3,
        title="Dune",
        author="Frank Herbert",
        genre="Science Fiction",
        rating=4.3,
        year=1965,
        available=True,
    ),
    Book(
        id=4,
        title="Dune Messiah",
        author="Frank Herbert",
        genre="Science Fiction",
        rating=3.9,
        year=1969,
        available=True,
    ),
    Book(
        id=5,
        title="Nineteen Eighty-Four",
        author="George Orwell",
        genre="Dystopian",
        rating=4.2,
        year=1949,
        available=False,
    ),
    Book(
        id=6,
        title="Animal Farm",
        author="George Orwell",
        genre="Satire",
        rating=4.0,
        year=1945,
        available=True,
    ),
    Book(
        id=7,
        title="Murder on the Orient Express",
        author="Agatha Christie",
        genre="Mystery",
        rating=4.1,
        year=1934,
        available=True,
    ),
    Book(
        id=8,
        title="And Then There Were None",
        author="Agatha Christie",
        genre="Mystery",
        rating=4.4,
        year=1939,
        available=False,
    ),
    Book(
        id=9,
        title="Pride and Prejudice",
        author="Jane Austen",
        genre="Romance",
        rating=4.3,
        year=1813,
        available=True,
    ),
    Book(
        id=10,
        title="Emma",
        author="Jane Austen",
        genre="Romance",
        rating=3.8,
        year=1815,
        available=True,
    ),
    Book(
        id=11,
        title="A Wizard of Earthsea",
        author="Ursula K. Le Guin",
        genre="Fantasy",
        rating=4.0,
        year=1968,
        available=True,
    ),
    Book(
        id=12,
        title="The Left Hand of Darkness",
        author="Ursula K. Le Guin",
        genre="Science Fiction",
        rating=4.1,
        year=1969,
        available=False,
    ),
)
