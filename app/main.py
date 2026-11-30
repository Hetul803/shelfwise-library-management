from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from .database import Base, engine, get_db
from .models import Book, Category, Loan, Member
from .schemas import (
    BookCreate,
    BookUpdate,
    CategoryCreate,
    CategoryUpdate,
    DueDateUpdate,
    LoanCreate,
    MemberCreate,
    MemberUpdate,
)


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

def utcnow() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def sqlite_datetime(value: datetime) -> datetime:
    """Normalize an API datetime to naive UTC for SQLite comparisons."""
    if value.tzinfo is not None:
        return value.astimezone(UTC).replace(tzinfo=None)
    return value


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="ShelfWise API",
    version="1.0.0",
    description="REST API for books, categories, members, loans, and library statistics.",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def commit_or_conflict(db: Session, message: str):
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail=message) from exc


def require(db: Session, model, record_id: int, label: str):
    record = db.get(model, record_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"{label} not found")
    return record


def active_loan_count(db: Session, book_id: int) -> int:
    return db.scalar(
        select(func.count(Loan.id)).where(Loan.book_id == book_id, Loan.returned_at.is_(None))
    ) or 0


def category_json(category: Category) -> dict:
    return {"id": category.id, "name": category.name}


def book_json(db: Session, book: Book) -> dict:
    active = active_loan_count(db, book.id)
    return {
        "id": book.id,
        "title": book.title,
        "author": book.author,
        "isbn": book.isbn,
        "category_id": book.category_id,
        "category_name": book.category.name,
        "total_copies": book.total_copies,
        "available_copies": book.total_copies - active,
    }


def member_json(member: Member) -> dict:
    return {"id": member.id, "name": member.name, "email": member.email}


def loan_json(loan: Loan) -> dict:
    now = utcnow()
    return {
        "id": loan.id,
        "book_id": loan.book_id,
        "book_title": loan.book.title,
        "member_id": loan.member_id,
        "member_name": loan.member.name,
        "borrowed_at": loan.borrowed_at.isoformat(),
        "due_at": loan.due_at.isoformat(),
        "returned_at": loan.returned_at.isoformat() if loan.returned_at else None,
        "status": "returned" if loan.returned_at else ("overdue" if loan.due_at < now else "active"),
    }


@app.get("/", include_in_schema=False)
def frontend():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/categories", status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db)):
    category = Category(name=payload.name)
    db.add(category)
    commit_or_conflict(db, "A category with this name already exists")
    db.refresh(category)
    return category_json(category)


@app.get("/api/categories")
def list_categories(db: Session = Depends(get_db)):
    rows = db.scalars(select(Category).order_by(Category.name)).all()
    return [category_json(row) for row in rows]


@app.get("/api/categories/{category_id}")
def get_category(category_id: int, db: Session = Depends(get_db)):
    return category_json(require(db, Category, category_id, "Category"))


@app.put("/api/categories/{category_id}")
def update_category(category_id: int, payload: CategoryUpdate, db: Session = Depends(get_db)):
    category = require(db, Category, category_id, "Category")
    category.name = payload.name
    commit_or_conflict(db, "A category with this name already exists")
    db.refresh(category)
    return category_json(category)


@app.delete("/api/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: int, db: Session = Depends(get_db)):
    category = require(db, Category, category_id, "Category")
    db.delete(category)
    commit_or_conflict(db, "Cannot delete a category that is used by books")
    return Response(status_code=204)


@app.post("/api/books", status_code=status.HTTP_201_CREATED)
def create_book(payload: BookCreate, db: Session = Depends(get_db)):
    require(db, Category, payload.category_id, "Category")
    book = Book(**payload.model_dump())
    db.add(book)
    commit_or_conflict(db, "A book with this ISBN already exists")
    db.refresh(book)
    return book_json(db, book)


@app.get("/api/books")
def list_books(
    q: str | None = Query(default=None, max_length=100),
    db: Session = Depends(get_db),
):
    stmt = select(Book).options(joinedload(Book.category)).order_by(Book.title)
    if q and q.strip():
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(or_(Book.title.ilike(pattern), Book.author.ilike(pattern), Book.isbn.ilike(pattern)))
    return [book_json(db, book) for book in db.scalars(stmt).all()]


@app.get("/api/books/{book_id}")
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = require(db, Book, book_id, "Book")
    return book_json(db, book)


@app.put("/api/books/{book_id}")
def update_book(book_id: int, payload: BookUpdate, db: Session = Depends(get_db)):
    book = require(db, Book, book_id, "Book")
    require(db, Category, payload.category_id, "Category")
    if payload.total_copies < active_loan_count(db, book_id):
        raise HTTPException(
            status_code=409,
            detail="Total copies cannot be lower than the number of active loans",
        )
    for field, value in payload.model_dump().items():
        setattr(book, field, value)
    commit_or_conflict(db, "A book with this ISBN already exists")
    db.refresh(book)
    return book_json(db, book)


@app.delete("/api/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    book = require(db, Book, book_id, "Book")
    db.delete(book)
    commit_or_conflict(db, "Cannot delete a book that has loan history")
    return Response(status_code=204)


@app.post("/api/members", status_code=status.HTTP_201_CREATED)
def create_member(payload: MemberCreate, db: Session = Depends(get_db)):
    member = Member(**payload.model_dump())
    db.add(member)
    commit_or_conflict(db, "A member with this email already exists")
    db.refresh(member)
    return member_json(member)


@app.get("/api/members")
def list_members(db: Session = Depends(get_db)):
    return [member_json(row) for row in db.scalars(select(Member).order_by(Member.name)).all()]


@app.get("/api/members/{member_id}")
def get_member(member_id: int, db: Session = Depends(get_db)):
    return member_json(require(db, Member, member_id, "Member"))


@app.put("/api/members/{member_id}")
def update_member(member_id: int, payload: MemberUpdate, db: Session = Depends(get_db)):
    member = require(db, Member, member_id, "Member")
    member.name = payload.name
    member.email = payload.email
    commit_or_conflict(db, "A member with this email already exists")
    db.refresh(member)
    return member_json(member)


@app.delete("/api/members/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_member(member_id: int, db: Session = Depends(get_db)):
    member = require(db, Member, member_id, "Member")
    db.delete(member)
    commit_or_conflict(db, "Cannot delete a member who has loan history")
    return Response(status_code=204)


@app.post("/api/loans", status_code=status.HTTP_201_CREATED)
def checkout_book(payload: LoanCreate, db: Session = Depends(get_db)):
    book = require(db, Book, payload.book_id, "Book")
    require(db, Member, payload.member_id, "Member")
    if active_loan_count(db, book.id) >= book.total_copies:
        raise HTTPException(status_code=409, detail="No copies of this book are available")
    borrowed_at = utcnow()
    due_at = sqlite_datetime(payload.due_at) if payload.due_at else (borrowed_at + timedelta(days=14))
    if due_at <= borrowed_at:
        raise HTTPException(status_code=422, detail="Due date must be after the checkout time")
    loan = Loan(
        book_id=book.id,
        member_id=payload.member_id,
        borrowed_at=borrowed_at,
        due_at=due_at,
    )
    db.add(loan)
    db.commit()
    db.refresh(loan)
    return loan_json(loan)


@app.get("/api/loans")
def list_loans(
    loan_status: str | None = Query(default=None, alias="status", pattern="^(active|returned|overdue)$"),
    limit: int | None = Query(default=None, ge=1, le=100),
    db: Session = Depends(get_db),
):
    now = utcnow()
    stmt = (
        select(Loan)
        .options(joinedload(Loan.book), joinedload(Loan.member))
        .order_by(Loan.borrowed_at.desc())
    )
    if loan_status == "active":
        stmt = stmt.where(Loan.returned_at.is_(None))
    elif loan_status == "returned":
        stmt = stmt.where(Loan.returned_at.is_not(None))
    elif loan_status == "overdue":
        stmt = stmt.where(Loan.returned_at.is_(None), Loan.due_at < now)
    if limit:
        stmt = stmt.limit(limit)
    return [loan_json(row) for row in db.scalars(stmt).all()]


@app.patch("/api/loans/{loan_id}/due-date")
def update_due_date(loan_id: int, payload: DueDateUpdate, db: Session = Depends(get_db)):
    loan = require(db, Loan, loan_id, "Loan")
    if loan.returned_at:
        raise HTTPException(status_code=409, detail="A returned loan cannot be updated")
    due_at = sqlite_datetime(payload.due_at)
    if due_at <= loan.borrowed_at:
        raise HTTPException(status_code=422, detail="Due date must be after the checkout time")
    loan.due_at = due_at
    db.commit()
    db.refresh(loan)
    return loan_json(loan)


@app.post("/api/loans/{loan_id}/return")
def return_book(loan_id: int, db: Session = Depends(get_db)):
    loan = require(db, Loan, loan_id, "Loan")
    if loan.returned_at:
        raise HTTPException(status_code=409, detail="This loan has already been returned")
    loan.returned_at = utcnow()
    db.commit()
    db.refresh(loan)
    return loan_json(loan)


@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db)):
    now = utcnow()
    total_books = db.scalar(select(func.count(Book.id))) or 0
    total_copies = db.scalar(select(func.coalesce(func.sum(Book.total_copies), 0))) or 0
    members = db.scalar(select(func.count(Member.id))) or 0
    active_loans = db.scalar(select(func.count(Loan.id)).where(Loan.returned_at.is_(None))) or 0
    overdue_loans = db.scalar(
        select(func.count(Loan.id)).where(Loan.returned_at.is_(None), Loan.due_at < now)
    ) or 0
    return {
        "total_books": total_books,
        "total_copies": total_copies,
        "available_copies": total_copies - active_loans,
        "members": members,
        "active_loans": active_loans,
        "overdue_loans": overdue_loans,
    }
