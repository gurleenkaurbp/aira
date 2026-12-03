
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from app.core.config import settings


# --------------------------------------------------
# 1. Create SQLAlchemy Database Engine
# --------------------------------------------------

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
    echo=False
)


# --------------------------------------------------
# 2. Create SQLAlchemy Session Factory
# --------------------------------------------------

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


# --------------------------------------------------
# 3. Create Declarative Base
# --------------------------------------------------

class Base(DeclarativeBase):
    """
    Base class for SQLAlchemy ORM models.

    Future database models will inherit from this class.
    """
    pass


# --------------------------------------------------
# 4. Database Dependency for FastAPI
# --------------------------------------------------

def get_db():
    """
    Creates a database session for an API request.

    The session is automatically closed after
    the request has completed.
    """

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()
