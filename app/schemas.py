from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CleanModel(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)


class CategoryCreate(CleanModel):
    name: str = Field(min_length=1, max_length=100)


class CategoryUpdate(CategoryCreate):
    pass


class BookCreate(CleanModel):
    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=150)
    isbn: str = Field(min_length=3, max_length=32)
    category_id: int = Field(gt=0)
    total_copies: int = Field(gt=0)


class BookUpdate(BookCreate):
    pass


class MemberCreate(CleanModel):
    name: str = Field(min_length=1, max_length=150)
    email: str = Field(min_length=5, max_length=254)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        if value.count("@") != 1 or "." not in value.split("@", 1)[1]:
            raise ValueError("Enter a valid email address")
        return value.lower()


class MemberUpdate(MemberCreate):
    pass


class LoanCreate(CleanModel):
    book_id: int = Field(gt=0)
    member_id: int = Field(gt=0)
    due_at: datetime | None = None


class DueDateUpdate(CleanModel):
    due_at: datetime
