from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# -------------------------------
# SQLite Database URL
# -------------------------------
SQLALCHEMY_DATABASE_URL = "sqlite:///./library.db"

# -------------------------------
# Create Engine
# (connect_args only needed for SQLite)
# -------------------------------
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# -------------------------------
# Create Session Factory
# -------------------------------
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# -------------------------------
# Base class for ORM models
# -------------------------------
Base = declarative_base()
