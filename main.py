from fastapi import FastAPI, Depends, HTTPException, status, Response, Request
from sqlalchemy.orm import Session
from typing import List
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.openapi.utils import get_openapi
from datetime import timedelta

from backend.auth import create_access_token
from backend import models, schema
from backend.database import SessionLocal, engine
from backend.hashing import Hash
from backend.middleware import AuthMiddleware

app = FastAPI()
app.add_middleware(AuthMiddleware)
models.Base.metadata.create_all(bind=engine)

# -------------------------------
# Swagger UI with JWT Auth
# -------------------------------
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="Library API",
        version="1.0.0",
        description="Library Management System with JWT Auth & Role-based Access",
        routes=app.routes,
    )

    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT"
        }
    }

    for path in openapi_schema["paths"].values():
        for operation in path.values():
            operation["security"] = [{"BearerAuth": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

# -------------------------------
# DB Session Dependency
# -------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# -------------------------------
# User Registration
# -------------------------------
@app.post("/users", response_model=schema.ShowUser)
def register_user(request: schema.UserCreate, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == request.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_pw = Hash.bcrypt(request.password)
    user = models.User(
        name=request.name,
        email=request.email,
        password=hashed_pw,
        role=request.role
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

# -------------------------------
# User Login
# -------------------------------
@app.post("/login")
def login_user(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form.username).first()
    if not user or not Hash.verify(user.password, form.password):
        raise HTTPException(status_code=400, detail="Invalid email or password")

    token = create_access_token(data={"user_id": user.id, "name": user.name, "role": user.role})
    return {"access_token": token, "token_type": "bearer"}

# -------------------------------
# Public: View Books
# -------------------------------
@app.get("/books", response_model=List[schema.ShowBook])
def get_all_books(db: Session = Depends(get_db)):
    return db.query(models.Book).all()

@app.get("/books/{id}", response_model=schema.ShowBook)
def get_single_book(id: int, db: Session = Depends(get_db)):
    book = db.query(models.Book).filter(models.Book.id == id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

# -------------------------------
# Admin: Add / Delete Books
# -------------------------------
@app.post("/books", response_model=schema.ShowBook)
def add_book(request: schema.BookCreate, req: Request, db: Session = Depends(get_db)):
    user = req.state.user
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")

    new_book = models.Book(title=request.title, author=request.author, available=True)
    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    return new_book

@app.delete("/books/{id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_book(id: int, req: Request, db: Session = Depends(get_db)):
    user = req.state.user
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")

    book = db.query(models.Book).filter(models.Book.id == id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    db.delete(book)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

# -------------------------------
# User: Borrow & Return
# -------------------------------
@app.post("/borrow/{book_id}")
def borrow_book(book_id: int, req: Request, db: Session = Depends(get_db)):
    user = req.state.user
    book = db.query(models.Book).filter(models.Book.id == book_id, models.Book.available == True).first()
    if not book:
        raise HTTPException(status_code=400, detail="Book not available")

    book.available = False
    borrow_entry = models.Borrow(book_id=book_id, user_id=user["user_id"])
    db.add(borrow_entry)
    db.commit()
    return {"message": f"Book '{book.title}' borrowed by {user['name']}"}

@app.post("/return/{book_id}")
def return_book(book_id: int, req: Request, db: Session = Depends(get_db)):
    user = req.state.user
    borrow_entry = db.query(models.Borrow).filter(
        models.Borrow.book_id == book_id,
        models.Borrow.user_id == user["user_id"]
    ).first()

    if not borrow_entry:
        raise HTTPException(status_code=400, detail="You have not borrowed this book")

    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    book.available = True
    db.delete(borrow_entry)
    db.commit()
    return {"message": f"Book '{book.title}' returned"}

# -------------------------------
# Debug Endpoint
# -------------------------------
@app.get("/secure")
def secured_route(req: Request):
    user = req.state.user
    return {"message": f"Hello {user['name']}, your role is {user['role']}"}

@app.get("/token-test")
def token_debug():
    token = create_access_token(data={"user_id": 999}, expires_delta=timedelta(seconds=60))
    return {"token": token, "note": "Expires in 60 seconds"}
