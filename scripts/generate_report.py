from pathlib import Path
from textwrap import wrap

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "PROJECT_REPORT.pdf"
SCREENSHOTS = ROOT / "docs" / "screenshots"
W, H = letter

NAVY = colors.HexColor("#10213E")
INK = colors.HexColor("#17233F")
MUTED = colors.HexColor("#68758B")
BLUE = colors.HexColor("#2E6DE6")
LIGHT_BLUE = colors.HexColor("#EDF3FF")
LINE = colors.HexColor("#DDE4EE")
CANVAS = colors.HexColor("#F5F7FB")
GREEN = colors.HexColor("#16845B")


def text(c, value, x, y, size=10, color=INK, font="Helvetica", max_width=None, leading=None):
    c.setFont(font, size)
    c.setFillColor(color)
    leading = leading or size * 1.35
    lines = [value]
    if max_width:
        avg = max(stringWidth("ABCDEFGHIJKLMNOPQRSTUVWXYZ", font, size) / 26, 1)
        lines = wrap(value, max(1, int(max_width / avg))) or [""]
    for line in lines:
        c.drawString(x, y, line)
        y -= leading
    return y


def paragraph(c, value, x, y, width, size=10, color=MUTED, leading=None):
    return text(c, value, x, y, size=size, color=color, max_width=width, leading=leading)


def header(c, title, page):
    c.setFillColor(NAVY)
    c.rect(0, H - 48, W, 48, stroke=0, fill=1)
    text(c, "SHELFWISE", 40, H - 30, 9, colors.white, "Helvetica-Bold")
    text(c, title, 122, H - 30, 9, colors.HexColor("#C7D4E8"), "Helvetica")
    text(c, str(page), W - 49, H - 30, 9, colors.white, "Helvetica-Bold")


def footer(c):
    c.setStrokeColor(LINE)
    c.line(40, 34, W - 40, 34)
    text(c, "Hetul Patel  |  Database Systems Project  |  November 30, 2026", 40, 20, 8, MUTED)


def title(c, value, subtitle=None):
    text(c, value, 44, H - 92, 23, INK, "Helvetica-Bold")
    if subtitle:
        paragraph(c, subtitle, 44, H - 113, W - 88, 10, MUTED)


def section(c, heading, body, x, y, width, accent=BLUE):
    c.setFillColor(accent)
    c.roundRect(x, y - 4, 5, 20, 2, stroke=0, fill=1)
    text(c, heading, x + 14, y, 13, INK, "Helvetica-Bold")
    return paragraph(c, body, x + 14, y - 23, width - 14, 10, MUTED, 14)


def bullet_list(c, items, x, y, width, size=10, gap=7):
    for item in items:
        c.setFillColor(BLUE)
        c.circle(x + 3, y + 3, 2.2, stroke=0, fill=1)
        y = paragraph(c, item, x + 14, y + 6, width - 14, size, INK, size * 1.35) - gap
    return y


def screenshot(c, path, x, y, width, height, label):
    c.setFillColor(colors.white)
    c.setStrokeColor(LINE)
    c.roundRect(x - 6, y - 6, width + 12, height + 30, 8, stroke=1, fill=1)
    c.drawImage(ImageReader(path), x, y, width=width, height=height, preserveAspectRatio=True, anchor="c", mask="auto")
    text(c, label, x, y + height + 10, 9, INK, "Helvetica-Bold")


def er_box(c, x, y, w, h, name, fields):
    c.setFillColor(colors.white)
    c.setStrokeColor(LINE)
    c.roundRect(x, y, w, h, 7, stroke=1, fill=1)
    c.setFillColor(NAVY)
    c.roundRect(x, y + h - 25, w, 25, 7, stroke=0, fill=1)
    c.rect(x, y + h - 25, w, 12, stroke=0, fill=1)
    text(c, name.upper(), x + 10, y + h - 17, 9, colors.white, "Helvetica-Bold")
    current = y + h - 42
    for field in fields:
        text(c, field, x + 10, current, 8, INK, "Courier")
        current -= 14


def architecture_box(c, x, y, w, h, heading, body):
    c.setFillColor(colors.white)
    c.setStrokeColor(LINE)
    c.roundRect(x, y, w, h, 9, stroke=1, fill=1)
    text(c, heading, x + 14, y + h - 24, 12, INK, "Helvetica-Bold")
    paragraph(c, body, x + 14, y + h - 43, w - 28, 9, MUTED, 12)


def build():
    c = canvas.Canvas(str(OUTPUT), pagesize=letter, pageCompression=1)
    c.setTitle("ShelfWise - Library Management System")
    c.setAuthor("Hetul Patel")

    # Page 1 - cover
    c.setFillColor(NAVY)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(colors.HexColor("#244A85"))
    c.circle(W - 40, H - 40, 190, stroke=0, fill=1)
    c.setFillColor(BLUE)
    c.circle(W - 40, H - 40, 118, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.roundRect(52, H - 206, 54, 54, 14, stroke=0, fill=1)
    text(c, "S", 70, H - 189, 26, BLUE, "Helvetica-Bold")
    text(c, "ShelfWise", 52, H - 268, 38, colors.white, "Helvetica-Bold")
    text(c, "Library Management System", 52, H - 302, 18, colors.HexColor("#C7D4E8"), "Helvetica")
    c.setStrokeColor(colors.HexColor("#4E6E9E"))
    c.line(52, H - 338, 310, H - 338)
    paragraph(c, "A relational database web application for managing books, categories, members, and lending activity.", 52, H - 374, 410, 13, colors.HexColor("#DCE6F5"), 19)
    text(c, "PROJECT REPORT", 52, 156, 10, colors.HexColor("#7FAAFF"), "Helvetica-Bold")
    text(c, "Hetul Patel", 52, 126, 16, colors.white, "Helvetica-Bold")
    text(c, "Submission: November 30, 2026", 52, 103, 10, colors.HexColor("#B7C5DB"))
    text(c, "Class presentation: December 1, 2026", 52, 83, 10, colors.HexColor("#B7C5DB"))
    text(c, "github.com/Hetul803/shelfwise-library-management", 52, 53, 9, colors.HexColor("#AFC6EA"))
    c.showPage()

    # Page 2
    header(c, "Introduction and objectives", 2)
    title(c, "1. Project overview", "A small, complete system that connects a usable interface to a normalized relational database.")
    y = section(c, "Problem statement", "Library staff need one dependable place to track catalog inventory, member records, and lending status. Spreadsheets or disconnected lists make it easy to lose relationships, allow duplicate identifiers, or lend a title with no available copy.", 44, H - 158, W - 88)
    y = section(c, "Objective", "ShelfWise demonstrates the core requirements of a database systems course through a local web application. Staff can maintain the four required entities and complete the checkout and return process using real database data.", 44, y - 35, W - 88)
    text(c, "Implemented capabilities", 44, y - 36, 13, INK, "Helvetica-Bold")
    y = bullet_list(c, [
        "Manage books, categories, and members with create, read, update, and delete operations.",
        "Search the catalog by title, author, or ISBN and calculate availability from active loans.",
        "Check out books, update due dates, return loans, and distinguish active, overdue, and returned records.",
        "Protect data with primary keys, foreign keys, uniqueness, checks, and application validation.",
        "Show live dashboard statistics and provide interactive API documentation at /docs.",
    ], 44, y - 62, W - 88)
    c.setFillColor(LIGHT_BLUE)
    c.roundRect(44, 82, W - 88, 74, 10, stroke=0, fill=1)
    text(c, "Scope", 60, 134, 11, BLUE, "Helvetica-Bold")
    paragraph(c, "The project runs entirely on one computer. It does not use Railway, Vercel, authentication, or frontend frameworks. After the Python packages are installed, the application works without internet access.", 60, 116, W - 120, 9, INK, 13)
    footer(c)
    c.showPage()

    # Page 3
    header(c, "Technology and architecture", 3)
    title(c, "2. Technology choices", "Each component keeps local setup short while preserving clear database behavior.")
    tech = [
        ("Python + FastAPI", "Defines readable REST routes, validates requests, serves the frontend, and generates OpenAPI documentation."),
        ("SQLite + SQLAlchemy", "Provides relational tables, joins, constraints, and transactions without a separate database server."),
        ("HTML + CSS + JavaScript", "Creates a responsive interface with no build step. Fetch requests exchange JSON with the backend."),
        ("pytest", "Exercises routes and database rules against a separate in-memory SQLite database."),
    ]
    y = H - 155
    for i, (heading, body) in enumerate(tech):
        x = 44 + (i % 2) * 260
        row_y = y - (i // 2) * 112
        architecture_box(c, x, row_y - 82, 236, 86, heading, body)
    text(c, "Application architecture", 44, H - 405, 14, INK, "Helvetica-Bold")
    architecture_box(c, 44, 244, 140, 88, "Browser", "Five responsive views send JSON requests with the Fetch API.")
    architecture_box(c, 236, 244, 140, 88, "FastAPI", "Routes validate input and enforce catalog and lending rules.")
    architecture_box(c, 428, 244, 140, 88, "SQLite", "Four related tables store catalog, members, and loan history.")
    c.setStrokeColor(BLUE)
    c.setLineWidth(2)
    c.line(184, 288, 236, 288)
    c.line(376, 288, 428, 288)
    text(c, "REST + JSON", 190, 300, 8, BLUE, "Helvetica-Bold")
    text(c, "SQLAlchemy", 384, 300, 8, BLUE, "Helvetica-Bold")
    y = section(c, "Local operation", "Uvicorn starts the backend and serves the frontend at http://127.0.0.1:8000. SQLite stores the data in a local file. The application does not need cloud deployment or internet access after setup.", 44, 195, W - 88)
    footer(c)
    c.showPage()

    # Page 4
    header(c, "Relational database design", 4)
    title(c, "3. Entities and relationships", "The schema contains exactly four main tables with enforced keys and constraints.")
    er_box(c, 50, 470, 205, 115, "categories", ["PK id", "UK name NOT NULL"])
    er_box(c, 355, 430, 205, 155, "books", ["PK id", "title NOT NULL", "author NOT NULL", "UK isbn NOT NULL", "FK category_id", "total_copies > 0"])
    er_box(c, 50, 225, 205, 115, "members", ["PK id", "name NOT NULL", "UK email NOT NULL"])
    er_box(c, 355, 205, 205, 155, "loans", ["PK id", "FK book_id", "FK member_id", "borrowed_at", "due_at", "returned_at NULL"])
    c.setStrokeColor(BLUE)
    c.setLineWidth(2)
    c.line(255, 525, 355, 525)
    c.line(458, 430, 458, 360)
    c.line(255, 283, 355, 283)
    text(c, "1", 266, 535, 8, BLUE, "Helvetica-Bold")
    text(c, "many", 319, 535, 8, BLUE, "Helvetica-Bold")
    text(c, "1 book to many loans", 413, 393, 8, BLUE, "Helvetica-Bold")
    text(c, "1", 266, 293, 8, BLUE, "Helvetica-Bold")
    text(c, "many", 319, 293, 8, BLUE, "Helvetica-Bold")
    y = section(c, "Integrity and inventory", "SQLite foreign-key enforcement is enabled on every connection. Unique constraints prevent repeated ISBNs and emails. Restricted deletes preserve loan history. Available copies equal total copies minus active loans, and inventory cannot be reduced below the active-loan count.", 44, 165, W - 88)
    footer(c)
    c.showPage()

    # Page 5
    header(c, "Backend API", 5)
    title(c, "4. REST API and business rules", "FastAPI uses standard HTTP methods, JSON responses, and readable validation errors.")
    rows = [
        ("Books", "POST, GET, PUT, DELETE", "Catalog CRUD and GET /api/books?q=... search"),
        ("Categories", "POST, GET, PUT, DELETE", "Subject CRUD with protected delete"),
        ("Members", "POST, GET, PUT, DELETE", "Member CRUD with unique email"),
        ("Loans", "POST, GET, PATCH", "Checkout, list/filter, due-date update, and return"),
        ("Dashboard", "GET", "Live inventory, member, active, and overdue totals"),
    ]
    y = H - 155
    c.setFillColor(NAVY)
    c.roundRect(44, y - 23, W - 88, 28, 5, stroke=0, fill=1)
    for x, label in [(56, "RESOURCE"), (165, "METHODS"), (304, "PURPOSE")]:
        text(c, label, x, y - 13, 8, colors.white, "Helvetica-Bold")
    y -= 36
    for index, row in enumerate(rows):
        c.setFillColor(colors.white if index % 2 == 0 else CANVAS)
        c.rect(44, y - 34, W - 88, 38, stroke=0, fill=1)
        text(c, row[0], 56, y - 10, 9, INK, "Helvetica-Bold")
        text(c, row[1], 165, y - 10, 8, BLUE, "Helvetica-Bold")
        paragraph(c, row[2], 304, y - 7, 250, 8, MUTED, 10)
        y -= 38
    text(c, "Checkout workflow", 44, y - 30, 14, INK, "Helvetica-Bold")
    steps = [
        ("1", "Validate request", "Confirm the referenced book and member exist."),
        ("2", "Calculate availability", "Count loans where returned_at is NULL."),
        ("3", "Create the loan", "Insert checkout and due timestamps only when a copy is available."),
        ("4", "Return safely", "Set returned_at once; reject a duplicate return with HTTP 409."),
    ]
    step_y = y - 86
    for number, heading, body in steps:
        c.setFillColor(BLUE)
        c.circle(62, step_y + 8, 14, stroke=0, fill=1)
        text(c, number, 58, step_y + 4, 10, colors.white, "Helvetica-Bold")
        text(c, heading, 88, step_y + 10, 10, INK, "Helvetica-Bold")
        paragraph(c, body, 88, step_y - 7, 450, 9, MUTED, 12)
        step_y -= 61
    footer(c)
    c.showPage()

    # Page 6
    header(c, "Frontend implementation", 6)
    title(c, "5. Working interface", "These screenshots were captured from the running FastAPI application using the seeded SQLite database.")
    screenshot(c, SCREENSHOTS / "dashboard.jpg", 52, 310, 228, 242, "Dashboard - live calculated statistics")
    screenshot(c, SCREENSHOTS / "books.jpg", 332, 310, 228, 242, "Books - catalog form and search")
    y = section(c, "Five connected views", "Dashboard summarizes database state. Books supports search and CRUD. Members and Categories maintain their records. Loans connects members and available books, then shows active and returned history. Every control calls a real backend endpoint.", 44, 255, W - 88)
    y = section(c, "Interface behavior", "Forms include required fields and basic browser validation. The application displays loading data, success confirmations, and readable backend errors. Responsive CSS changes the layout for smaller screens and provides slide-out navigation.", 44, y - 34, W - 88)
    footer(c)
    c.showPage()

    # Page 7
    header(c, "Testing and conclusion", 7)
    title(c, "6. Verification results", "Automated and browser checks confirm the database rules and the user workflows.")
    c.setFillColor(LIGHT_BLUE)
    c.roundRect(44, 555, 205, 86, 10, stroke=0, fill=1)
    text(c, "14", 62, 597, 30, BLUE, "Helvetica-Bold")
    text(c, "automated tests passed", 62, 575, 10, INK, "Helvetica-Bold")
    c.setFillColor(colors.HexColor("#E8F7F0"))
    c.roundRect(269, 555, 205, 86, 10, stroke=0, fill=1)
    text(c, "0", 287, 597, 30, GREEN, "Helvetica-Bold")
    text(c, "test failures", 287, 575, 10, INK, "Helvetica-Bold")
    screenshot(c, SCREENSHOTS / "loans.jpg", 360, 255, 190, 202, "Loans - checkout and return interface")
    text(c, "Verification coverage", 44, 515, 13, INK, "Helvetica-Bold")
    y = bullet_list(c, [
        "CRUD operations, search, database relationships, and foreign-key enforcement.",
        "Uniqueness constraints, missing references, invalid input, and protected deletes.",
        "Checkout, unavailable inventory, return, duplicate return, due dates, and dashboard statistics.",
        "Running server checks for /, /docs, /api/health, and live dashboard data.",
        "Browser tests for catalog search, checkout, return, and responsive navigation.",
    ], 44, 491, 285, 9, 7)
    y = section(c, "Conclusion", "ShelfWise satisfies the assignment with a complete relational design, a functional frontend, CRUD APIs, a reproducible local setup, and verified behavior. The small architecture is easy to demonstrate and explain in class.", 44, 205, W - 88)
    c.setFillColor(NAVY)
    c.roundRect(44, 70, W - 88, 70, 10, stroke=0, fill=1)
    text(c, "PUBLIC GITHUB REPOSITORY", 60, 116, 9, colors.HexColor("#8EB3F4"), "Helvetica-Bold")
    text(c, "github.com/Hetul803/shelfwise-library-management", 60, 92, 11, colors.white, "Helvetica-Bold")
    footer(c)
    c.save()
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    build()
