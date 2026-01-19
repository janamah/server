"""
Database initialization and session management

Handles SQLite database connection, session factory, and table creation.
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.pool import StaticPool

from models import Base

# Get database path from environment or use default
DB_FILE = os.getenv('DB_FILE', 'beacon_system.db')
DATABASE_URL = f'sqlite:///{DB_FILE}'

# Create engine
# For SQLite: use StaticPool for single-threaded development
# check_same_thread=False allows multiple threads (for Flask)
engine = create_engine(
    DATABASE_URL,
    connect_args={'check_same_thread': False},
    poolclass=StaticPool,
    echo=False  # Set to True to see SQL queries
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
ScopedSession = scoped_session(SessionLocal)


def get_db_session():
    """
    Get a new database session.
    Use as dependency in routes or for manual queries.
    """
    return SessionLocal()


def init_db():
    """
    Initialize database: create all tables.
    Called on application startup.
    """
    Base.metadata.create_all(bind=engine)
    print(f"[OK] Database initialized at {DB_FILE}")


def drop_db():
    """
    Drop all tables (development only).
    WARNING: Deletes all data!
    """
    Base.metadata.drop_all(bind=engine)
    print("[WARNING] All tables dropped!")


def reset_db():
    """
    Reset database: drop all tables and recreate them.
    WARNING: Deletes all data!
    """
    drop_db()
    init_db()
    print("[OK] Database reset complete")
