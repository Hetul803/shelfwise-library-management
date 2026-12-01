# ShelfWise Library Management System

**Student:** Hetul Patel

**Student number:** S00346831

ShelfWise is a small database project for managing library books, categories, members, and loans. It has a browser interface, a FastAPI backend, and a local SQLite database.

The project runs on one computer. Railway, Vercel, and internet access are not required after the Python packages have been installed.

![ShelfWise dashboard](docs/screenshots/dashboard.jpg)

## Main functions

- Add, view, edit, delete, and search books
- Add, view, edit, and delete categories and members
- Check out and return books
- Track available copies and loan status
- Show current library totals on the dashboard

## System flow

```mermaid
flowchart LR
    A["Browser<br/>HTML, CSS, JavaScript"] <--> B["FastAPI<br/>API routes"]
    B <--> C["SQLAlchemy<br/>database queries"]
    C <--> D[("SQLite<br/>shelfwise.db")]
```

The browser sends HTTP requests to FastAPI. FastAPI uses SQLAlchemy to read or change the SQLite database, then returns HTML or JSON to the browser.

## Database design

| Table | Purpose | Main relationships |
| --- | --- | --- |
| `categories` | Stores category names | One category has many books |
| `books` | Stores book details and copy totals | Each book belongs to one category and can have many loans |
| `members` | Stores library members | One member can have many loans |
| `loans` | Stores checkout, due, and return dates | Each loan refers to one book and one member |

The database uses primary keys, foreign keys, unique values, and check constraints. The complete SQL definition is in [`schema.sql`](schema.sql).

## Technology used

- Python
- FastAPI and Uvicorn
- SQLAlchemy
- SQLite
- HTML, CSS, and JavaScript
- pytest

## Run on a local computer

Python 3.11 or newer is required.

### macOS or Linux

```bash
git clone https://github.com/Hetul803/shelfwise-library-management.git
cd shelfwise-library-management
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m app.seed
python -m uvicorn app.main:app --reload
```

### Windows PowerShell

```powershell
git clone https://github.com/Hetul803/shelfwise-library-management.git
cd shelfwise-library-management
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m app.seed
python -m uvicorn app.main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in a browser. Press `Ctrl+C` in the terminal to stop the server.

The `python -m app.seed` command creates `shelfwise.db` and adds sample records. Running it again does not duplicate the data.

## Run the tests

With the virtual environment active:

```bash
python -m pytest -q
```

Expected result:

```text
14 passed
```

## CRUD API summary

| Resource | Operations |
| --- | --- |
| Books | Create, read, update, delete, and search |
| Categories | Create, read, update, and delete |
| Members | Create, read, update, and delete |
| Loans | Check out, list, update a due date, and return |

FastAPI also provides API documentation at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) while the server is running.

## Project files

```text
app/                      Application code and frontend
tests/                    Automated tests
docs/screenshots/         Screenshot used in this README
schema.sql                Relational database schema
requirements.txt          Python packages
PROJECT_REPORT.pdf        Project report
CLASS_PRESENTATION.pptx   Class presentation
```

Repository: https://github.com/Hetul803/shelfwise-library-management
