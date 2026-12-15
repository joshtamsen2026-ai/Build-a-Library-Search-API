# Library Search API

A FastAPI router for searching a library catalog with path and query
parameters: look up a book by ID; filter by genre and rating; sort; limit; and
list an author's books. Every parameter is validated, so bad input gets a
clear `422` and unknown IDs get a `404`.

```text
library-search-api/
├── app/
│   ├── main.py            # create_app(): builds the app, mounts the router at /books
│   ├── routers/
│   │   └── books.py       # the three endpoints and their parameter rules
│   ├── library.py         # Library: lookups, filtering and sorting over the catalog
│   ├── sample_data.py     # 12 books and the author directory
│   └── schemas.py         # Book, Author, SortField, ErrorResponse
├── tests/                 # endpoint tests and Library unit tests
├── pyproject.toml         # pytest, mypy, pyright and ruff settings
├── requirements.txt       # runtime dependencies
└── requirements-dev.txt   # plus test and lint tools
```

## Set up

From this folder (Windows):

```powershell
py -3 -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
```

## Run

```powershell
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000/docs> (add `--port 8003` to use another port).

## Endpoints

| Method | Path                               | Success                         | Errors                                 |
| ------ | ---------------------------------- | ------------------------------- | -------------------------------------- |
| GET    | `/books/{book_id}`                 | `200`, the book                 | `404` unknown ID, `422` invalid ID     |
| GET    | `/books`                           | `200`, matching books           | `422` invalid query parameter          |
| GET    | `/books/authors/{author_id}/books` | `200`, the author's books       | `404` unknown author, `422` invalid ID |

A book looks like this:

```json
{
  "id": 1,
  "title": "The Hobbit",
  "author": "J.R.R. Tolkien",
  "genre": "Fantasy",
  "rating": 4.6,
  "year": 1937,
  "available": true
}
```

### Search parameters (`GET /books`)

| Parameter    | Type    | Default  | Rule                                                        |
| ------------ | ------- | -------- | ----------------------------------------------------------- |
| `genre`      | string  | none     | 1–50 characters; matches ignoring case                      |
| `min_rating` | float   | `0.0`    | `0.0`–`5.0`, a finite number                                |
| `sort_by`    | enum    | ID order | one of `title`, `author`, `rating`, `year`; sorts ascending |
| `limit`      | integer | `10`     | `1`–`100`                                                   |

Filters combine. Sorting happens before `limit`, and books that tie stay in ID
order. For example, `/books?genre=science fiction&min_rating=4&sort_by=rating`
returns the science fiction books rated 4.0 or more, lowest rated first.

### Author directory

| ID | Author            | Books in the catalog |
| -- | ----------------- | -------------------- |
| 1  | J.R.R. Tolkien    | 2                    |
| 2  | Frank Herbert     | 2                    |
| 3  | George Orwell     | 2                    |
| 4  | Agatha Christie   | 2                    |
| 5  | Jane Austen       | 2                    |
| 6  | Ursula K. Le Guin | 2                    |
| 7  | Octavia E. Butler | 0                    |

Author 7 shows the difference between a known author with no books (`200`,
`[]`) and an unknown author (`404`).

## Validation checks

Try these in Swagger UI or a browser:

| Request                             | Status | Why                                         |
| ----------------------------------- | ------ | ------------------------------------------- |
| `/books?sort_by=price`              | `422`  | `price` isn't a `SortField` choice          |
| `/books?min_rating=6`               | `422`  | above `5.0`                                 |
| `/books?min_rating=-1`              | `422`  | below `0.0`                                 |
| `/books?limit=0`                    | `422`  | below `1`                                   |
| `/books/999`                        | `404`  | no book has this ID                         |
| `/books/authors/999/books`          | `404`  | no author has this ID                       |
| `/books/abc`                        | `422`  | not an integer                              |

Each `422` names the parameter and the problem:

```json
{
  "detail": [
    {
      "type": "enum",
      "loc": ["query", "sort_by"],
      "msg": "Input should be 'title', 'author', 'rating' or 'year'",
      "input": "price",
      "ctx": { "expected": "'title', 'author', 'rating' or 'year'" }
    }
  ]
}
```

## Check

```powershell
pytest
mypy app tests
ruff check .
ruff format --check .
```
