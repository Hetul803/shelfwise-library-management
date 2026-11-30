from datetime import UTC, timedelta

from sqlalchemy import text

from app.models import utcnow


def test_health_and_frontend(client):
    assert client.get("/api/health").json() == {"status": "ok"}
    page = client.get("/")
    assert page.status_code == 200
    assert "ShelfWise" in page.text


def test_category_crud(client):
    created = client.post("/api/categories", json={"name": "Science"})
    assert created.status_code == 201
    category_id = created.json()["id"]
    assert client.get(f"/api/categories/{category_id}").json()["name"] == "Science"
    updated = client.put(f"/api/categories/{category_id}", json={"name": "Natural Science"})
    assert updated.status_code == 200
    assert updated.json()["name"] == "Natural Science"
    assert client.delete(f"/api/categories/{category_id}").status_code == 204
    assert client.get(f"/api/categories/{category_id}").status_code == 404


def test_book_crud_and_search(client):
    category_id = client.post("/api/categories", json={"name": "Fiction"}).json()["id"]
    payload = {
        "title": "The Great Gatsby",
        "author": "F. Scott Fitzgerald",
        "isbn": "9780743273565",
        "category_id": category_id,
        "total_copies": 4,
    }
    created = client.post("/api/books", json=payload)
    assert created.status_code == 201
    book_id = created.json()["id"]
    assert created.json()["available_copies"] == 4
    assert client.get("/api/books?q=gatsby").json()[0]["id"] == book_id
    payload["total_copies"] = 5
    updated = client.put(f"/api/books/{book_id}", json=payload)
    assert updated.json()["total_copies"] == 5
    assert client.delete(f"/api/books/{book_id}").status_code == 204


def test_member_crud_and_email_normalization(client):
    created = client.post("/api/members", json={"name": "Daniel Kim", "email": "DANIEL@EXAMPLE.COM"})
    assert created.status_code == 201
    member_id = created.json()["id"]
    assert created.json()["email"] == "daniel@example.com"
    updated = client.put(
        f"/api/members/{member_id}",
        json={"name": "Daniel J. Kim", "email": "daniel.kim@example.com"},
    )
    assert updated.json()["name"] == "Daniel J. Kim"
    assert client.delete(f"/api/members/{member_id}").status_code == 204


def test_uniqueness_constraints(client, sample_records):
    duplicate_isbn = client.post(
        "/api/books",
        json={
            "title": "Another Book",
            "author": "Another Author",
            "isbn": sample_records["book"]["isbn"],
            "category_id": sample_records["category"]["id"],
            "total_copies": 2,
        },
    )
    assert duplicate_isbn.status_code == 409
    duplicate_email = client.post(
        "/api/members", json={"name": "Other Maya", "email": "MAYA@example.com"}
    )
    assert duplicate_email.status_code == 409
    duplicate_category = client.post("/api/categories", json={"name": "Computer Science"})
    assert duplicate_category.status_code == 409


def test_invalid_input_and_missing_relationship(client):
    assert client.post("/api/members", json={"name": "Bad", "email": "not-an-email"}).status_code == 422
    response = client.post(
        "/api/books",
        json={"title": "Bad", "author": "Bad", "isbn": "123", "category_id": 999, "total_copies": 0},
    )
    assert response.status_code == 422
    response = client.post(
        "/api/books",
        json={"title": "Book", "author": "Author", "isbn": "123", "category_id": 999, "total_copies": 1},
    )
    assert response.status_code == 404


def test_checkout_changes_availability_and_lists_relationships(client, sample_records):
    loan = client.post(
        "/api/loans",
        json={"book_id": sample_records["book"]["id"], "member_id": sample_records["member"]["id"]},
    )
    assert loan.status_code == 201
    assert loan.json()["book_title"] == "Database System Concepts"
    assert loan.json()["member_name"] == "Maya Johnson"
    assert loan.json()["status"] == "active"
    assert client.get(f"/api/books/{sample_records['book']['id']}").json()["available_copies"] == 0
    assert len(client.get("/api/loans?status=active").json()) == 1


def test_unavailable_inventory_is_rejected(client, sample_records):
    payload = {"book_id": sample_records["book"]["id"], "member_id": sample_records["member"]["id"]}
    assert client.post("/api/loans", json=payload).status_code == 201
    second_member = client.post("/api/members", json={"name": "Sofia", "email": "sofia@example.com"}).json()
    payload["member_id"] = second_member["id"]
    response = client.post("/api/loans", json=payload)
    assert response.status_code == 409
    assert "No copies" in response.json()["detail"]


def test_return_and_duplicate_return(client, sample_records):
    loan_id = client.post(
        "/api/loans",
        json={"book_id": sample_records["book"]["id"], "member_id": sample_records["member"]["id"]},
    ).json()["id"]
    returned = client.post(f"/api/loans/{loan_id}/return")
    assert returned.status_code == 200
    assert returned.json()["status"] == "returned"
    assert returned.json()["returned_at"] is not None
    assert client.post(f"/api/loans/{loan_id}/return").status_code == 409
    assert client.get(f"/api/books/{sample_records['book']['id']}").json()["available_copies"] == 1


def test_update_due_date_and_invalid_due_date(client, sample_records):
    checkout_due = (utcnow() + timedelta(days=14)).replace(tzinfo=UTC).isoformat().replace("+00:00", "Z")
    loan = client.post(
        "/api/loans",
        json={
            "book_id": sample_records["book"]["id"],
            "member_id": sample_records["member"]["id"],
            "due_at": checkout_due,
        },
    ).json()
    new_due = (utcnow() + timedelta(days=30)).replace(tzinfo=UTC).isoformat().replace("+00:00", "Z")
    response = client.patch(f"/api/loans/{loan['id']}/due-date", json={"due_at": new_due})
    assert response.status_code == 200
    assert response.json()["due_at"].startswith(new_due[:16])
    invalid = client.patch(
        f"/api/loans/{loan['id']}/due-date",
        json={"due_at": (utcnow() - timedelta(days=5)).isoformat()},
    )
    assert invalid.status_code == 422


def test_inventory_cannot_drop_below_active_loans(client, sample_records):
    book = sample_records["book"]
    client.put(
        f"/api/books/{book['id']}",
        json={**{k: book[k] for k in ["title", "author", "isbn", "category_id"]}, "total_copies": 2},
    )
    client.post(
        "/api/loans",
        json={"book_id": book["id"], "member_id": sample_records["member"]["id"]},
    )
    second = client.post("/api/members", json={"name": "Liam", "email": "liam@example.com"}).json()
    client.post("/api/loans", json={"book_id": book["id"], "member_id": second["id"]})
    response = client.put(
        f"/api/books/{book['id']}",
        json={**{k: book[k] for k in ["title", "author", "isbn", "category_id"]}, "total_copies": 1},
    )
    assert response.status_code == 409


def test_referenced_records_cannot_be_deleted(client, sample_records):
    loan = client.post(
        "/api/loans",
        json={"book_id": sample_records["book"]["id"], "member_id": sample_records["member"]["id"]},
    )
    assert loan.status_code == 201
    assert client.delete(f"/api/categories/{sample_records['category']['id']}").status_code == 409
    assert client.delete(f"/api/books/{sample_records['book']['id']}").status_code == 409
    assert client.delete(f"/api/members/{sample_records['member']['id']}").status_code == 409


def test_dashboard_statistics(client, sample_records):
    overdue_due = (utcnow() - timedelta(days=1)).isoformat()
    loan = client.post(
        "/api/loans",
        json={
            "book_id": sample_records["book"]["id"],
            "member_id": sample_records["member"]["id"],
            "due_at": overdue_due,
        },
    )
    # A due date in the past is invalid at checkout, so create an active loan then move its due date.
    assert loan.status_code == 422
    loan_id = client.post(
        "/api/loans",
        json={"book_id": sample_records["book"]["id"], "member_id": sample_records["member"]["id"]},
    ).json()["id"]
    # Direct SQL simulates the passage of time without changing the API's validation rule.
    from app.models import Loan
    from app.database import get_db
    session = next(client.app.dependency_overrides[get_db]())
    saved_loan = session.get(Loan, loan_id)
    saved_loan.borrowed_at = utcnow() - timedelta(days=5)
    saved_loan.due_at = utcnow() - timedelta(days=1)
    session.commit()
    stats = client.get("/api/dashboard").json()
    assert stats == {
        "total_books": 1,
        "total_copies": 1,
        "available_copies": 0,
        "members": 1,
        "active_loans": 1,
        "overdue_loans": 1,
    }


def test_sqlite_foreign_keys_are_enabled(db_session):
    assert db_session.execute(text("PRAGMA foreign_keys")).scalar_one() == 1
