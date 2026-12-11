from sqlalchemy.orm import Session
from datetime import date
import models
import schemas


def create_book(db: Session, book: schemas.BookCreate):
    available = book.available_copies
    if available is None:
        available = book.total_copies
    obj = models.Book(**book.model_dump(exclude={"available_copies"}), available_copies=available)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

def get_books(db: Session):
    return db.query(models.Book).all()

def get_book(db: Session, book_id: int):
    return db.query(models.Book).filter(models.Book.book_id == book_id).first()

def update_book(db: Session, book_id: int, data: schemas.BookCreate):
    obj = get_book(db, book_id)
    if obj:
        for key, value in data.model_dump(exclude={"book_id"}).items():
            if value is not None:
                setattr(obj, key, value)
        db.commit()
        db.refresh(obj)
    return obj

def delete_book(db: Session, book_id: int):
    obj = get_book(db, book_id)
    if obj:
        db.delete(obj)
        db.commit()
    return obj


def create_member(db: Session, member: schemas.MemberCreate):
    obj = models.Member(**member.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

def get_members(db: Session):
    return db.query(models.Member).all()

def get_member(db: Session, member_id: int):
    return db.query(models.Member).filter(models.Member.member_id == member_id).first()

def update_member(db: Session, member_id: int, data: schemas.MemberCreate):
    obj = get_member(db, member_id)
    if obj:
        for key, value in data.model_dump(exclude={"member_id"}).items():
            setattr(obj, key, value)
        db.commit()
        db.refresh(obj)
    return obj

def delete_member(db: Session, member_id: int):
    obj = get_member(db, member_id)
    if obj:
        db.delete(obj)
        db.commit()
    return obj


def get_issues(db: Session):
    return db.query(models.Issue).all()

def get_issue(db: Session, issue_id: int):
    return db.query(models.Issue).filter(models.Issue.issue_id == issue_id).first()

def issue_book(db: Session, data: schemas.IssueCreate):
    book = get_book(db, data.book_id)
    member = get_member(db, data.member_id)
    if not book or not member:
        return None, "Book or member not found"
    if book.available_copies <= 0:
        return None, "No copies available"
    obj = models.Issue(**data.model_dump(), status="Issued")
    book.available_copies -= 1
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj, None

def return_book(db: Session, issue_id: int):
    obj = get_issue(db, issue_id)
    if not obj:
        return None, "Issue record not found"
    if obj.status == "Returned":
        return None, "Book already returned"
    book = get_book(db, obj.book_id)
    if book:
        book.available_copies += 1
    obj.status = "Returned"
    obj.return_date = date.today()
    db.commit()
    db.refresh(obj)
    return obj, None
