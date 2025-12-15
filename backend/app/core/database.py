from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# For MVP, we use SQLite. later replace with Postgres URL from env
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./decisioai.db")

engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
