# ShelfWise Database Design

## Entity-relationship diagram

```mermaid
erDiagram
    CATEGORIES ||--o{ BOOKS : contains
    BOOKS ||--o{ LOANS : appears_in
    MEMBERS ||--o{ LOANS : borrows

    CATEGORIES {
        integer id PK
        varchar name UK
    }
    BOOKS {
        integer id PK
        varchar title
        varchar author
        varchar isbn UK
        integer category_id FK
        integer total_copies
    }
    MEMBERS {
        integer id PK
        varchar name
        varchar email UK
    }
    LOANS {
        integer id PK
        integer book_id FK
        integer member_id FK
        datetime borrowed_at
        datetime due_at
        datetime returned_at nullable
    }
```

## Tables and constraints

| Table | Key constraints | Purpose |
| --- | --- | --- |
| `categories` | Primary key `id`; unique, required `name` | Organizes books by subject |
| `books` | Primary key `id`; unique ISBN; required category foreign key; `total_copies > 0` | Stores catalog and inventory data |
| `members` | Primary key `id`; unique, required email | Stores library borrowers |
| `loans` | Primary key `id`; required book/member foreign keys; due date after checkout; return at or after checkout | Stores lending history and active loans |

SQLite foreign-key enforcement is enabled for every database connection with `PRAGMA foreign_keys=ON`. Foreign keys use `ON DELETE RESTRICT`, so a category with books and a book or member with loan history cannot be deleted.

## Relationships

- One category can contain zero or many books; each book has one category.
- One book can have zero or many loans; each loan has one book.
- One member can have zero or many loans; each loan has one member.
- `returned_at IS NULL` identifies an active loan.

## Inventory rule

```text
available copies = books.total_copies - count(active loans for the book)
```

The checkout endpoint rejects a request when this result is zero. The book update endpoint rejects an inventory reduction below the active-loan count.

## Recreating the schema

The application runs `Base.metadata.create_all()` at startup and during seeding. On a fresh checkout:

```bash
python -m app.seed
```

The equivalent SQL is available in [`schema.sql`](../schema.sql).
