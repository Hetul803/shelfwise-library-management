# Verification Results

Verification date: November 30, 2026

## Automated test suite

Command:

```bash
python -m pytest -q
```

Result: **14 passed, 0 failed**.

Coverage includes:

- API and frontend health checks
- Category, book, and member CRUD
- Book search
- Unique ISBN, email, and category rules
- Input validation and missing foreign-key targets
- Checkout and available-copy calculation
- Unavailable inventory rejection
- Return and duplicate-return rejection
- Due-date update validation
- Inventory reductions below active loans
- Protected deletion of referenced records
- Dashboard totals and overdue counts
- SQLite foreign-key enforcement

## Runtime verification

- `python -m app.seed` created 4 categories, 6 books, 4 members, and 3 sample loans.
- `GET /api/health` returned `{"status":"ok"}`.
- `GET /api/dashboard` returned 6 titles, 16 total copies, 14 available copies, 4 members, 2 active loans, and 1 overdue loan before the browser workflow check.
- `/`, `/docs`, and all tested API endpoints returned successfully from a running Uvicorn server.

## Browser verification

The running application was tested through its real interface:

- Opened the Dashboard, Books, and Loans views.
- Searched the catalog for `database` and received the matching title.
- Checked out *The Pragmatic Programmer* to Liam Brown.
- Returned that same loan and observed the success message and restored availability.
- Verified the mobile breakpoint and slide-out navigation at 390 pixels wide.
- Captured genuine screenshots under `docs/screenshots/`.
