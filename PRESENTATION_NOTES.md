# ShelfWise Presentation Notes

Presentation date: December 1, 2026

Target length: about 4 minutes

## One-sentence explanation

ShelfWise is a local library application that uses a relational database to connect books, categories, members, and loans.

## Before class

Run these commands from the project folder:

```bash
source .venv/bin/activate
python -m app.seed
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`. Keep `http://127.0.0.1:8000/docs` ready in another tab.

## Slide 1 - What I built

"My project is ShelfWise, a small library management system. Library staff can manage books, categories, members, and loans. The goal is to demonstrate a complete relational database application with a working frontend and backend."

## Slide 2 - How it works

"The frontend uses plain HTML, CSS, and JavaScript. JavaScript sends requests to FastAPI. FastAPI uses SQLAlchemy to read and write the SQLite database. Everything runs on one computer, so the project does not need Railway, Vercel, or internet access after setup."

## Slide 3 - Database design

"The database has four tables. Categories contains book categories. Books stores each title and its inventory. Members stores library users. Loans connects one book with one member. Primary keys identify rows, and foreign keys connect the tables."

## Slide 4 - Frontend demonstration

"The dashboard shows live totals from the database. The Books, Members, and Categories pages provide CRUD forms. The Loans page checks out and returns books. All information shown on the screen comes from the SQLite database."

## Slide 5 - CRUD and checkout

"CRUD means create, read, update, and delete. The frontend calls REST API routes for these operations. During checkout, the server counts active loans for the selected book. If no copy is available, the server rejects the checkout. Returning a book sets the loan's return time."

## Slide 6 - Testing and conclusion

"Fourteen automated tests passed. I also tested search, checkout, return, and the responsive layout in a browser. The GitHub repository contains the source code, report, presentation, screenshots, and exact recreation steps."

## Simple live demonstration

1. Show the Dashboard and explain that the totals come from SQL queries.
2. Open Books and search for `database`.
3. Open Loans, choose a member and an available book, then check it out.
4. Return the same book and show that availability increases again.
5. Open `/docs` and point out the CRUD API routes.

## Key terms to remember

- **Relational database:** data stored in related tables.
- **Primary key:** a unique ID for one row.
- **Foreign key:** a field that connects a row to another table.
- **CRUD:** create, read, update, and delete.
- **API:** the routes used by the frontend to communicate with the backend.

## Likely professor questions

### Why did you choose a relational database?

The data has clear entities and relationships. Books belong to categories, while loans connect books and members. Keys and constraints keep those relationships consistent.

### What are primary keys and foreign keys?

A primary key uniquely identifies a row. A foreign key stores the primary key of a related row and prevents invalid references.

### What is the relationship between books and loans?

One book can have many loan records over time. Each loan refers to exactly one book, so this is a one-to-many relationship.

### What is CRUD?

CRUD stands for create, read, update, and delete, the four basic data operations used by the catalog, members, and categories.

### How does the frontend communicate with the backend?

JavaScript uses `fetch` to send HTTP requests to REST endpoints. The server and browser exchange JSON.

### What happens during checkout?

The API verifies the book and member, counts the book's active loans, checks availability, and inserts a new loan with checkout and due timestamps.

### How do you prevent unavailable borrowing?

Available copies equal total copies minus active loans. Checkout returns HTTP 409 when the available count is zero.

### Why SQLite instead of MySQL?

SQLite supports the relational features required by this project and does not need a separate database server. That makes the classroom demonstration simple.

### Does the project need deployment or internet access?

No. After the packages are installed, FastAPI and SQLite run locally on the same computer. The browser connects to `127.0.0.1`, not to a cloud service.

### How can the database be recreated?

On a fresh checkout, `python -m app.seed` creates the tables from the SQLAlchemy models and adds sample data. `schema.sql` documents the equivalent SQL.
