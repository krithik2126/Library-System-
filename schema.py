from pydantic import BaseModel

# -------------------------------
# Book Schemas
# -------------------------------
class BookBase(BaseModel):
    title: str
    author: str

class BookCreate(BookBase):
    """Request body for creating a book (admin only)."""
    pass

class ShowBook(BookBase):
    id: int
    available: bool

    class Config:
        #orm_mode = True
        from_attributes = True
        


# -------------------------------
# User Schemas
# -------------------------------
class UserBase(BaseModel):
    name: str
    email: str

class UserCreate(UserBase):
    password: str
    role: str = "user"  # "admin" or "user"

class ShowUser(UserBase):
    id: int
    role: str

    class Config:
        #orm_mode = True
        from_attributes = True


# -------------------------------
# Token Schema (Login Response)
# -------------------------------
class Token(BaseModel):
    access_token: str
    token_type: str
