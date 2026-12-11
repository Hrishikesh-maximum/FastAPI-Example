from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import date

class BookCreate(BaseModel):
    book_id: int
    title: str
    author: str
    category: Optional[str] = None
    total_copies: int = 1
    available_copies: Optional[int] = None

class BookResponse(BookCreate):
    model_config = ConfigDict(from_attributes=True)

class MemberCreate(BaseModel):
    member_id: int
    member_name: str
    email: str
    phone: Optional[str] = None

class MemberResponse(MemberCreate):
    model_config = ConfigDict(from_attributes=True)

class IssueCreate(BaseModel):
    issue_id: int
    book_id: int
    member_id: int
    issue_date: date

class IssueResponse(BaseModel):
    issue_id: int
    book_id: int
    member_id: int
    issue_date: date
    return_date: Optional[date] = None
    status: str
    model_config = ConfigDict(from_attributes=True)
