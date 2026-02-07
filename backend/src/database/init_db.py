"""
Database initialization script.

This script creates all database tables defined in SQLModel entities.
It is idempotent and safe to run multiple times.

Usage:
    python -m backend.src.database.init_db

Environment Variables:
    DATABASE_URL: PostgreSQL connection string (required)
"""

import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from sqlmodel import SQLModel
from backend.src.database.connection import create_db_engine
from backend.src.models import Task, User  # Import all models to register them


def init_database() -> None:
    """
    Initialize database by creating all tables.

    This function:
    1. Creates database engine from environment variables
    2. Creates all tables defined in SQLModel entities (users, tasks)
    3. Sets up foreign key constraints (tasks.user_id -> users.id)
    4. Handles errors gracefully with informative messages

    The operation is idempotent - safe to run multiple times.
    Existing tables are not modified or dropped.

    Tables Created:
        - users: User reference table for authentication
        - tasks: Task table with foreign key to users

    Raises:
        ValueError: If DATABASE_URL is not set
        Exception: If database connection or table creation fails
    """
    try:
        print("Initializing database...")

        # Create engine
        engine = create_db_engine()
        print(f"✓ Connected to database")

        # Create all tables (users first, then tasks due to foreign key)
        SQLModel.metadata.create_all(engine)
        print(f"✓ Database tables created successfully")

        # List created tables
        table_names = [table.name for table in SQLModel.metadata.sorted_tables]
        print(f"✓ Tables: {', '.join(table_names)}")

        # Cleanup
        engine.dispose()
        print(f"✓ Database initialization complete")

    except ValueError as e:
        print(f"✗ Configuration error: {e}", file=sys.stderr)
        print(f"  Please set DATABASE_URL in your .env file", file=sys.stderr)
        sys.exit(1)

    except Exception as e:
        print(f"✗ Database initialization failed: {e}", file=sys.stderr)
        print(f"  Check your DATABASE_URL and network connectivity", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    init_database()
