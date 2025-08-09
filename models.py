from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

# -------------------------------
# User Table
# -------------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    role = Column(String, default="user", nullable=False)

    # One-to-many: User → Borrow
    borrowed_books = relationship("Borrow", back_populates="user")


# -------------------------------
# Book Table
# -------------------------------
class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    author = Column(String, nullable=False)
    available = Column(Boolean, default=True)

    # One-to-many: Book → Borrow
    borrowed_by = relationship("Borrow", back_populates="book")


# -------------------------------
# Borrow Table
# -------------------------------
class Borrow(Base):
    __tablename__ = "borrowed"

    id = Column(Integer, primary_key=True, index=True)
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Many-to-one: Borrow → User / Book
    user = relationship("User", back_populates="borrowed_books")
    book = relationship("Book", back_populates="borrowed_by")
