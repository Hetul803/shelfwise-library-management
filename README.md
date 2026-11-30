# ShelfWise - Library Management System

ShelfWise is a compact database systems project for managing a library catalog, members, categories, and book loans. A FastAPI server exposes REST endpoints and serves a responsive HTML/CSS/JavaScript interface. SQLite stores all application data through SQLAlchemy.

**Repository:** https://github.com/Hetul803/shelfwise-library-management

![ShelfWise dashboard](docs/screenshots/dashboard.jpg)

## Features

- Dashboard totals for titles, copies, available inventory, members, active loans, and overdue loans
- Book create, read, update, delete, and search operations
- Member and category CRUD operations
- Checkout, due-date update, loan filtering, and book return
- Inventory validation that prevents unavailable checkout and reductions below active loans
- Unique ISBN, email, and category-name constraints
- Protected relationships and SQLite foreign-key enforcement
- Interactive OpenAPI documentation at `/docs`
- Realistic seed data and a pytest test suite

## Technology stack

- Python 3.11 or newer (verified with Python 3.14)
- FastAPI and Uvicorn
- SQLite and SQLAlchemy
- Pydantic validation
- Plain HTML, CSS, and JavaScript
- pytest and FastAPI TestClient

## Database design

ShelfWise has exactly four main tables:

- `categories`: a unique category name
- `books`: title, author, unique ISBN, category foreign key, and positive inventory count
- `members`: member name and unique email
- `loans`: book and member foreign keys plus checkout, due, and optional return timestamps

One category has many books. One book has many loans. One member has many loans. Available copies equal `total_copies - active_loans`.

See [database design](docs/DATABASE_DESIGN.md) and the reproducible [SQL schema](schema.sql).

## Fresh setup

```bash
git clone https://github.com/Hetul803/shelfwise-library-management.git
cd shelfwise-library-management
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed
uvicorn app.main:app --reload
```

Open:

- Application: http://127.0.0.1:8000
- API documentation: http://127.0.0.1:8000/docs

The `python -m app.seed` command creates `shelfwise.db`, builds the schema, and inserts sample categories, books, members, and loans. It skips seeding when data already exists.

To recreate the database from scratch, stop the server, remove only the generated `shelfwise.db` file, and run `python -m app.seed` again. The SQLAlchemy models are the application's initialization source; `schema.sql` documents the equivalent SQL schema.

## Run tests

```bash
source .venv/bin/activate
python -m pytest -q
```

The suite covers the frontend health check, all CRUD resources, search, relationships, uniqueness, invalid input, checkout, unavailable inventory, return, duplicate return, due dates, protected deletion, inventory rules, foreign-key enforcement, and dashboard totals.

The optional report-generation dependencies are separated in `requirements-docs.txt` so the application install stays small.

## API summary

| Resource | Operations |
| --- | --- |
| Categories | `POST /api/categories`, `GET /api/categories`, `GET/PUT/DELETE /api/categories/{id}` |
| Books | `POST /api/books`, `GET /api/books?q=...`, `GET/PUT/DELETE /api/books/{id}` |
| Members | `POST /api/members`, `GET /api/members`, `GET/PUT/DELETE /api/members/{id}` |
| Loans | `POST /api/loans`, `GET /api/loans`, `PATCH /api/loans/{id}/due-date`, `POST /api/loans/{id}/return` |
| Dashboard | `GET /api/dashboard` |

FastAPI returns JSON with readable errors and standard status codes such as `201`, `204`, `404`, `409`, and `422`.

## Project structure

```text
app/
  database.py        SQLite engine, sessions, and foreign-key setup
  models.py          Four SQLAlchemy table models and relationships
  schemas.py         Request validation models
  main.py            FastAPI routes and frontend serving
  seed.py            Reproducible sample data
  static/            HTML, CSS, and JavaScript interface
tests/               Automated API and database tests
docs/                Design, screenshots, and verification notes
schema.sql           Equivalent SQL schema
PROJECT_REPORT.pdf   Written course report
CLASS_PRESENTATION.pptx
PRESENTATION_NOTES.md
```

## Design decisions

SQLite keeps local setup simple while still supporting primary keys, foreign keys, uniqueness, checks, joins, and transactions. SQLAlchemy keeps the database operations readable and provides a reproducible schema. FastAPI serves both the interface and API, so the complete system runs with one command and without frontend build tools.
