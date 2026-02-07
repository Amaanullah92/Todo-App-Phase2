"""
Database migration: Add users table with foreign key constraint.

This migration:
1. Creates users table with id, email, created_at, last_seen, is_active
2. Adds foreign key constraint from tasks.user_id to users.id
3. Handles existing tasks by creating placeholder users

Run this migration before starting the server with the updated models.

Usage:
    python backend/src/database/migrate_add_users_table.py
"""

import os
import sys
from datetime import datetime

from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError


def get_database_url() -> str:
    """Get database URL from environment variable."""
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise ValueError(
            "DATABASE_URL environment variable is not set. "
            "Please set it in your .env file or environment."
        )
    return database_url


def run_migration():
    """
    Run migration to add users table and foreign key constraint.

    Steps:
    1. Create users table
    2. Migrate existing tasks by creating user records
    3. Add foreign key constraint from tasks to users
    """
    print("=" * 60)
    print("Database Migration: Add Users Table")
    print("=" * 60)

    try:
        # Get database connection
        database_url = get_database_url()
        engine = create_engine(database_url, echo=True)

        with engine.connect() as conn:
            print("\n[1/5] Checking if users table already exists...")
            result = conn.execute(text("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables
                    WHERE table_name = 'users'
                );
            """))
            users_table_exists = result.scalar()

            if users_table_exists:
                print("✓ Users table already exists. Skipping creation.")
            else:
                print("\n[2/5] Creating users table...")
                conn.execute(text("""
                    CREATE TABLE users (
                        id VARCHAR(255) PRIMARY KEY,
                        email VARCHAR(255) NOT NULL,
                        created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                        last_seen TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                        is_active BOOLEAN NOT NULL DEFAULT TRUE
                    );
                """))
                print("✓ Users table created successfully")

                print("\n[3/5] Creating index on users.email...")
                conn.execute(text("""
                    CREATE INDEX idx_users_email ON users(email);
                """))
                print("✓ Index created successfully")

            print("\n[4/5] Migrating existing tasks (creating user records)...")
            # Get distinct user_ids from tasks table
            result = conn.execute(text("""
                SELECT DISTINCT user_id FROM tasks;
            """))
            existing_user_ids = [row[0] for row in result]

            if existing_user_ids:
                print(f"Found {len(existing_user_ids)} unique users in tasks table")

                # Create user records for existing task owners
                for user_id in existing_user_ids:
                    # Check if user already exists
                    result = conn.execute(
                        text("SELECT id FROM users WHERE id = :user_id"),
                        {"user_id": user_id}
                    )
                    if result.first() is None:
                        # Create placeholder user
                        conn.execute(
                            text("""
                                INSERT INTO users (id, email, created_at, last_seen, is_active)
                                VALUES (:user_id, :email, :created_at, :last_seen, :is_active)
                            """),
                            {
                                "user_id": user_id,
                                "email": f"{user_id}@placeholder.local",
                                "created_at": datetime.utcnow(),
                                "last_seen": datetime.utcnow(),
                                "is_active": True
                            }
                        )
                        print(f"  ✓ Created user record for: {user_id}")
                    else:
                        print(f"  - User already exists: {user_id}")
            else:
                print("No existing tasks found. No user migration needed.")

            print("\n[5/5] Adding foreign key constraint...")
            # Check if foreign key already exists
            result = conn.execute(text("""
                SELECT constraint_name
                FROM information_schema.table_constraints
                WHERE table_name = 'tasks'
                AND constraint_type = 'FOREIGN KEY'
                AND constraint_name = 'tasks_user_id_fkey';
            """))
            fk_exists = result.first() is not None

            if fk_exists:
                print("✓ Foreign key constraint already exists")
            else:
                conn.execute(text("""
                    ALTER TABLE tasks
                    ADD CONSTRAINT tasks_user_id_fkey
                    FOREIGN KEY (user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE;
                """))
                print("✓ Foreign key constraint added successfully")

            # Commit all changes
            conn.commit()

        print("\n" + "=" * 60)
        print("✓ Migration completed successfully!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Restart your FastAPI server")
        print("2. Test authentication with JWT tokens")
        print("3. Verify users are created automatically on first login")
        print("4. Verify cascading deletes work (delete user -> tasks deleted)")

    except SQLAlchemyError as e:
        print(f"\n✗ Migration failed: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    # Load environment variables from .env file
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        print("Warning: python-dotenv not installed. Using system environment variables.")

    run_migration()
