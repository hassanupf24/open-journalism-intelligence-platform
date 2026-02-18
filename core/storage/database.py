"""Database - SQLAlchemy-based persistence."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from contextlib import contextmanager
from pathlib import Path

Base = declarative_base()

class Database:
    """Database connection manager."""
    
    def __init__(self, db_url: str = "sqlite:///ojip.db"):
        self.engine = create_engine(db_url, echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)
    
    def create_tables(self):
        Base.metadata.create_all(self.engine)
    
    @contextmanager
    def session(self):
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

_db_instance = None

def get_db(db_url: str = "sqlite:///ojip.db") -> Database:
    global _db_instance
    if _db_instance is None:
        _db_instance = Database(db_url)
    return _db_instance
