"""Database connection and session management."""
from sqlmodel import SQLModel, create_engine, Session

from settings import settings

engine = create_engine(settings.database_url, echo=False)


def create_db_and_tables():
    """Create database tables."""
    SQLModel.metadata.create_all(engine)


def get_session():
    """Get database session."""
    with Session(engine) as session:
        yield session

