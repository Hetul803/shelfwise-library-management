from datetime import timedelta

from sqlalchemy import select

from .database import Base, SessionLocal, engine
from .models import Book, Category, Loan, Member, utcnow


def seed_database():
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if db.scalar(select(Category.id).limit(1)):
            print("Database already contains data; seed skipped.")
            return

        categories = [
            Category(name="Computer Science"),
            Category(name="Fiction"),
            Category(name="History"),
            Category(name="Science"),
        ]
        db.add_all(categories)
        db.flush()

        books = [
            Book(title="Clean Code", author="Robert C. Martin", isbn="9780132350884", category_id=categories[0].id, total_copies=3),
            Book(title="Database System Concepts", author="Silberschatz, Korth and Sudarshan", isbn="9780078022159", category_id=categories[0].id, total_copies=2),
            Book(title="The Great Gatsby", author="F. Scott Fitzgerald", isbn="9780743273565", category_id=categories[1].id, total_copies=4),
            Book(title="Sapiens", author="Yuval Noah Harari", isbn="9780062316097", category_id=categories[2].id, total_copies=2),
            Book(title="A Brief History of Time", author="Stephen Hawking", isbn="9780553380163", category_id=categories[3].id, total_copies=3),
            Book(title="The Pragmatic Programmer", author="David Thomas and Andrew Hunt", isbn="9780135957059", category_id=categories[0].id, total_copies=2),
        ]
        members = [
            Member(name="Maya Johnson", email="maya.johnson@example.com"),
            Member(name="Daniel Kim", email="daniel.kim@example.com"),
            Member(name="Sofia Martinez", email="sofia.martinez@example.com"),
            Member(name="Liam Brown", email="liam.brown@example.com"),
        ]
        db.add_all(books + members)
        db.flush()

        now = utcnow()
        db.add_all(
            [
                Loan(book_id=books[0].id, member_id=members[0].id, borrowed_at=now - timedelta(days=3), due_at=now + timedelta(days=11)),
                Loan(book_id=books[1].id, member_id=members[1].id, borrowed_at=now - timedelta(days=18), due_at=now - timedelta(days=4)),
                Loan(book_id=books[2].id, member_id=members[2].id, borrowed_at=now - timedelta(days=21), due_at=now - timedelta(days=7), returned_at=now - timedelta(days=10)),
            ]
        )
        db.commit()
        print("ShelfWise sample data created.")


if __name__ == "__main__":
    seed_database()
