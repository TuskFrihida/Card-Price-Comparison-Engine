"""
Database setup using SQLAlchemy.

The whole point of this file: the rest of the app talks to "the database"
without caring whether it's SQLite (now) or PostgreSQL (later). We only change
the DATABASE_URL in .env to switch.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings

# SQLite needs one special flag when used with a web server (multiple threads).
# Other databases (PostgreSQL) don't need it, so we add it conditionally.
connect_args = {}
if settings.database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

# The "engine" is the actual connection to the database.
engine = create_engine(settings.database_url, connect_args=connect_args)

# A "session" is one conversation with the database (one set of reads/writes).
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class that all our table models inherit from.
Base = declarative_base()


def get_db():
    """
    FastAPI dependency. Gives an endpoint a database session and makes sure
    it's always closed afterwards, even if an error happens.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
