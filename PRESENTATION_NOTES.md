# ShelfWise Presentation Notes

Target length: 4-5 minutes

## Slide 1 - Project objective (35 seconds)

ShelfWise is a small library management system for staff. The goal was to show a complete relational database application, not just a database script. Staff can manage the catalog, members, categories, and loans in one local web application. The project is available at https://github.com/Hetul803/shelfwise-library-management.

## Slide 2 - Technologies and architecture (45 seconds)

The browser uses plain HTML, CSS, and JavaScript. It sends JSON requests to a FastAPI server. FastAPI validates the input, applies the business rules, and uses SQLAlchemy to read and write SQLite. The same FastAPI process serves both the interface and the REST API, so the whole system starts with one Uvicorn command. FastAPI also creates the interactive `/docs` page.

## Slide 3 - Relational database (50 seconds)

The schema has exactly four main tables. Categories has a one-to-many relationship with books. Books and members each have a one-to-many relationship with loans. Every table has a primary key. The loans table stores foreign keys for the selected book and member. Unique constraints protect category names, ISBNs, and member emails. SQLite foreign-key enforcement prevents broken references.

## Slide 4 - Frontend features (45 seconds)

The screenshots come from the running application. The dashboard calculates live totals from the database. The Books view supports search and full CRUD. Members and Categories provide simple add, edit, and delete forms. The Loans view lets staff choose a member and an available book, check it out, filter loan history, and return it. Success and error messages explain each result.

## Slide 5 - API and loan workflow (50 seconds)

CRUD means create, read, update, and delete. ShelfWise exposes those operations as REST routes. During checkout, the server looks up the book and member, counts active loans for that book, compares the count with total copies, and creates the loan only when a copy is available. Returning a loan sets `returned_at`. A second return is rejected. The server also blocks inventory reductions below active loans.

## Slide 6 - Testing and conclusion (45 seconds)

Fourteen automated tests passed. They cover CRUD, relationships, uniqueness, invalid input, checkout, unavailable inventory, returns, dashboard statistics, protected deletes, and foreign-key enforcement. I also ran the real server and tested catalog search, checkout, return, and the responsive layout in a browser. The project can be recreated by installing `requirements.txt`, running `python -m app.seed`, and starting Uvicorn.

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

SQLite supports the relational features needed here without a separate database server. That makes the classroom setup short and reproducible. A larger multi-user system could move to MySQL or PostgreSQL later.

### How can the database be recreated?

On a fresh checkout, `python -m app.seed` creates the tables from the SQLAlchemy models and adds sample data. `schema.sql` documents the equivalent SQL.
