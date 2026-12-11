from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas, crud
from database import SessionLocal, engine

app = FastAPI(title="Library Management API")
models.Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/books/", response_model=schemas.BookResponse)
def add_book(book: schemas.BookCreate, db: Session = Depends(get_db)):
    if crud.get_book(db, book.book_id):
        raise HTTPException(status_code=400, detail="Book ID already exists")
    if book.total_copies < 1:
        raise HTTPException(status_code=400, detail="Total copies must be at least 1")
    available = book.available_copies if book.available_copies is not None else book.total_copies
    if available < 0 or available > book.total_copies:
        raise HTTPException(status_code=400, detail="Invalid available copies")
    return crud.create_book(db, book)

@app.get("/books/", response_model=list[schemas.BookResponse])
def list_books(db: Session = Depends(get_db)):
    return crud.get_books(db)

@app.get("/books/{book_id}", response_model=schemas.BookResponse)
def find_book(book_id: int, db: Session = Depends(get_db)):
    obj = crud.get_book(db, book_id)
    if not obj: raise HTTPException(status_code=404, detail="Book not found")
    return obj

@app.put("/books/{book_id}", response_model=schemas.BookResponse)
def edit_book(book_id: int, book: schemas.BookCreate, db: Session = Depends(get_db)):
    obj = crud.update_book(db, book_id, book)
    if not obj: raise HTTPException(status_code=404, detail="Book not found")
    return obj

@app.delete("/books/{book_id}", response_model=schemas.BookResponse)
def remove_book(book_id: int, db: Session = Depends(get_db)):
    obj = crud.delete_book(db, book_id)
    if not obj: raise HTTPException(status_code=404, detail="Book not found")
    return obj

@app.post("/members/", response_model=schemas.MemberResponse)
def add_member(member: schemas.MemberCreate, db: Session = Depends(get_db)):
    if crud.get_member(db, member.member_id):
        raise HTTPException(status_code=400, detail="Member ID already exists")
    return crud.create_member(db, member)

@app.get("/members/", response_model=list[schemas.MemberResponse])
def list_members(db: Session = Depends(get_db)):
    return crud.get_members(db)

@app.get("/members/{member_id}", response_model=schemas.MemberResponse)
def find_member(member_id: int, db: Session = Depends(get_db)):
    obj = crud.get_member(db, member_id)
    if not obj: raise HTTPException(status_code=404, detail="Member not found")
    return obj

@app.put("/members/{member_id}", response_model=schemas.MemberResponse)
def edit_member(member_id: int, member: schemas.MemberCreate, db: Session = Depends(get_db)):
    obj = crud.update_member(db, member_id, member)
    if not obj: raise HTTPException(status_code=404, detail="Member not found")
    return obj

@app.delete("/members/{member_id}", response_model=schemas.MemberResponse)
def remove_member(member_id: int, db: Session = Depends(get_db)):
    obj = crud.delete_member(db, member_id)
    if not obj: raise HTTPException(status_code=404, detail="Member not found")
    return obj


@app.post("/issues/", response_model=schemas.IssueResponse)
def issue_book(issue: schemas.IssueCreate, db: Session = Depends(get_db)):
    if crud.get_issue(db, issue.issue_id):
        raise HTTPException(status_code=400, detail="Issue ID already exists")
    obj, error = crud.issue_book(db, issue)
    if error: raise HTTPException(status_code=400, detail=error)
    return obj

@app.get("/issues/", response_model=list[schemas.IssueResponse])
def list_issues(db: Session = Depends(get_db)):
    return crud.get_issues(db)

@app.post("/issues/{issue_id}/return", response_model=schemas.IssueResponse)
def return_issued_book(issue_id: int, db: Session = Depends(get_db)):
    obj, error = crud.return_book(db, issue_id)
    if error:
        code = 404 if error == "Issue record not found" else 400
        raise HTTPException(status_code=code, detail=error)
    return obj
