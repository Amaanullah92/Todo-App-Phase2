#!/usr/bin/env python3
"""
Migration: Add user_id column to tasks table

This migration adds the user_id column to the tasks table if it doesn't exist,
along with the necessary indexes for query performance.

Idempotent: Safe to run multiple times - checks for existence before creating.
"""

import os
import sys
from datetime import datetime

import psycopg2
from psycopg2 import sql
from dotenv import load_dotenv


def log(message: str) -> None:
    """Log migration progress with timestamp."""
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}")


def check_column_exists(cursor, table_name: str, column_name: str) -> bool:
    """Check if a column exists in a table."""
    cursor.execute(
        """
        SELECT EXISTS (
            SELECT 1
            FROM information_schema.columns
            WHERE table_name = %s
            AND column_name = %s
        );
        """,
        (table_name, column_name)
    )
    return cursor.fetchone()[0]


def check_index_exists(cursor, index_name: str) -> bool:
    """Check if an index exists."""
    cursor.execute(
        """
        SELECT EXISTS (
            SELECT 1
            FROM pg_indexes
            WHERE indexname = %s
        );
        """,
        (index_name,)
    )
    return cursor.fetchone()[0]


def run_migration(database_url: str) -> None:
    """Execute the migration."""
    log("Starting migration: Add user_id to tasks table")

    conn = None
    try:
        # Connect to database
        log(f"Connecting to database...")
        conn = psycopg2.connect(database_url)
        conn.autocommit = False
        cursor = conn.cursor()

        # Check if user_id column exists
        log("Checking if user_id column exists...")
        column_exists = check_column_exists(cursor, "tasks", "user_id")

        if column_exists:
            log("✓ user_id column already exists")
        else:
            log("Adding user_id column...")
            cursor.execute(
                """
                ALTER TABLE tasks
                ADD COLUMN user_id VARCHAR(255) NOT NULL DEFAULT 'system';
                """
            )
            log("✓ user_id column added")

        # Check if single-column index exists
        log("Checking if idx_tasks_user_id index exists...")
        single_index_exists = check_index_exists(cursor, "idx_tasks_user_id")

        if single_index_exists:
            log("✓ idx_tasks_user_id index already exists")
        else:
            log("Creating idx_tasks_user_id index...")
            cursor.execute(
                """
                CREATE INDEX idx_tasks_user_id ON tasks(user_id);
                """
            )
            log("✓ idx_tasks_user_id index created")

        # Check if composite index exists
        log("Checking if idx_tasks_user_id_id index exists...")
        composite_index_exists = check_index_exists(cursor, "idx_tasks_user_id_id")

        if composite_index_exists:
            log("✓ idx_tasks_user_id_id index already exists")
        else:
            log("Creating idx_tasks_user_id_id composite index...")
            cursor.execute(
                """
                CREATE INDEX idx_tasks_user_id_id ON tasks(user_id, id);
                """
            )
            log("✓ idx_tasks_user_id_id composite index created")

        # Commit transaction
        conn.commit()
        log("✓ Migration completed successfully")

        # Verify final state
        log("\nVerifying final state...")
        cursor.execute(
            """
            SELECT column_name, data_type, character_maximum_length, is_nullable
            FROM information_schema.columns
            WHERE table_name = 'tasks' AND column_name = 'user_id';
            """
        )
        result = cursor.fetchone()
        if result:
            log(f"  Column: {result[0]}")
            log(f"  Type: {result[1]}({result[2]})")
            log(f"  Nullable: {result[3]}")

        cursor.execute(
            """
            SELECT indexname, indexdef
            FROM pg_indexes
            WHERE tablename = 'tasks' AND indexname LIKE '%user_id%'
            ORDER BY indexname;
            """
        )
        indexes = cursor.fetchall()
        log(f"\n  Indexes ({len(indexes)}):")
        for idx_name, idx_def in indexes:
            log(f"    - {idx_name}")

        cursor.close()

    except psycopg2.Error as e:
        if conn:
            conn.rollback()
        log(f"✗ Migration failed: {e}")
        sys.exit(1)

    except Exception as e:
        if conn:
            conn.rollback()
        log(f"✗ Unexpected error: {e}")
        sys.exit(1)

    finally:
        if conn:
            conn.close()
            log("Database connection closed")


def main():
    """Main entry point."""
    # Load environment variables
    env_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        ".env"
    )

    if os.path.exists(env_path):
        load_dotenv(env_path)
        log(f"Loaded environment from: {env_path}")
    else:
        log(f"Warning: .env file not found at {env_path}")

    # Get database URL
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        log("✗ ERROR: DATABASE_URL not found in environment")
        sys.exit(1)

    # Run migration
    run_migration(database_url)


if __name__ == "__main__":
    main()
