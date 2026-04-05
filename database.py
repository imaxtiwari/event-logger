"""SQLAlchemy engine, session factory, and FastAPI database dependency."""

import os
from collections.abc import Generator
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

_PROJECT_DIR = Path(__file__).resolve().parent
_ENV_PATH = _PROJECT_DIR / ".env"
load_dotenv(_ENV_PATH)

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL or not DATABASE_URL.strip():
    raise RuntimeError(
        "DATABASE_URL is not set or is empty. "
        f"Set it in {_ENV_PATH} (e.g. postgresql://user:pass@host:5432/dbname) "
        "or export DATABASE_URL in your environment before starting the application."
    )

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """Yield a database session for the request and close it when done.

    Use with FastAPI ``Depends(get_db)`` so each request gets its own session
    that is always closed after the response, even if an error occurs.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
