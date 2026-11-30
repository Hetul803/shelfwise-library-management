PRAGMA foreign_keys = ON;

CREATE TABLE categories (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    author VARCHAR(150) NOT NULL,
    isbn VARCHAR(32) NOT NULL UNIQUE,
    category_id INTEGER NOT NULL REFERENCES categories(id) ON DELETE RESTRICT,
    total_copies INTEGER NOT NULL CHECK (total_copies > 0)
);

CREATE TABLE members (
    id INTEGER PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    email VARCHAR(254) NOT NULL UNIQUE
);

CREATE TABLE loans (
    id INTEGER PRIMARY KEY,
    book_id INTEGER NOT NULL REFERENCES books(id) ON DELETE RESTRICT,
    member_id INTEGER NOT NULL REFERENCES members(id) ON DELETE RESTRICT,
    borrowed_at DATETIME NOT NULL,
    due_at DATETIME NOT NULL CHECK (due_at > borrowed_at),
    returned_at DATETIME NULL CHECK (returned_at IS NULL OR returned_at >= borrowed_at)
);

CREATE INDEX ix_loans_book_active ON loans(book_id, returned_at);
CREATE INDEX ix_loans_member ON loans(member_id);
