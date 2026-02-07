"""
Database connection management for Neon Serverless PostgreSQL.

This module provides:
- SQLModel engine creation with connection pooling
- Database session dependency injection for FastAPI
- Lifespan event handlers for connection lifecycle management
"""

import os
from typing import Generator
from contextlib import asynccontextmanager

from sqlmodel import Session, create_engine
from fastapi import FastAPI


# Global engine instance (initialized in lifespan)
engine = None


def get_database_url() -> str:
    """
    Get database URL from environment variables.

    Returns:
        str: PostgreSQL connection string

    Raises:
        ValueError: If DATABASE_URL is not set
    """
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise ValueError(
            "DATABASE_URL environment variable is not set. "
            "Please configure it in your .env file."
        )
    return database_url


def create_db_engine():
    """
    Create SQLModel engine with connection pooling optimized for Neon Serverless PostgreSQL.

    Configuration:
    - pool_size=5: Maximum number of connections to keep in the pool
    - max_overflow=10: Maximum number of connections that can be created beyond pool_size
    - pool_pre_ping=True: Verify connections before use (critical for serverless)

    Returns:
        Engine: SQLModel engine instance
    """
    database_url = get_database_url()

    return create_engine(
        database_url,
        echo=False,  # Set to True for SQL query logging during development
        pool_size=5,  # Keep pool small for serverless environment
        max_overflow=10,  # Allow burst capacity
        pool_pre_ping=True,  # Verify connections before use (handles stale connections)
        pool_recycle=3600,  # Recycle connections after 1 hour
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI lifespan event handler for database connection management.

    Startup:
    - Creates database engine with connection pooling
    - Initializes global engine instance

    Shutdown:
    - Disposes of all connections in the pool
    - Cleans up database resources

    Usage:
        app = FastAPI(lifespan=lifespan)
    """
    global engine

    # Startup: Create database engine
    engine = create_db_engine()
    print(f"✓ Database engine created with connection pooling")

    yield

    # Shutdown: Dispose of connections
    if engine:
        engine.dispose()
        print(f"✓ Database connections closed")


def get_session() -> Generator[Session, None, None]:
    """
    Dependency injection function for FastAPI endpoints.

    Provides a database session that is automatically closed after the request.

    Usage:
        @app.get("/api/tasks")
        def get_tasks(session: Session = Depends(get_session)):
            return session.query(Task).all()

    Yields:
        Session: SQLModel database session

    Raises:
        RuntimeError: If engine is not initialized (lifespan not configured)
    """
    if engine is None:
        raise RuntimeError(
            "Database engine is not initialized. "
            "Ensure FastAPI app uses lifespan context manager."
        )

    with Session(engine) as session:
        yield session
