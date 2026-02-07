# Database Migrations

This directory contains database migration scripts for the TODO application backend.

## Overview

Migrations are Python scripts that modify the database schema in a controlled, versioned manner. Each migration is idempotent (safe to run multiple times) and includes rollback capabilities where applicable.

## Migration Naming Convention

```
<number>_<description>.py
```

Example: `001_add_user_id_to_tasks.py`

## Running Migrations

### Prerequisites

1. Ensure `DATABASE_URL` is set in `backend/.env`
2. Install required dependencies: `pip install psycopg2-binary python-dotenv`

### Execute a Migration

```bash
cd backend
python migrations/<migration_file>.py
```

Example:
```bash
cd backend
python migrations/001_add_user_id_to_tasks.py
```

### Output

Migrations log their progress with timestamps:
```
[2026-01-31 21:17:11] Starting migration: Add user_id to tasks table
[2026-01-31 21:17:16] ✓ user_id column already exists
[2026-01-31 21:17:17] ✓ Migration completed successfully
```

## Available Migrations

### 001_add_user_id_to_tasks.py

**Purpose**: Add user_id column to tasks table for multi-user support

**Changes**:
- Adds `user_id VARCHAR(255) NOT NULL` column (if missing)
- Creates `idx_tasks_user_id` index for user-based queries
- Creates `idx_tasks_user_id_id` composite index for single task lookups

**Idempotency**: Checks for column and index existence before creating

**Default Value**: Uses 'system' as default for existing rows

## Migration Best Practices

1. **Always test migrations on a development database first**
2. **Backup production data before running migrations**
3. **Migrations should be idempotent** (safe to run multiple times)
4. **Include verification steps** to confirm successful execution
5. **Log all actions** for audit trail
6. **Handle existing data gracefully** with appropriate defaults

## Troubleshooting

### Connection Issues

If you see connection errors:
1. Verify `DATABASE_URL` in `.env` is correct
2. Check network connectivity to Neon database
3. Ensure SSL mode is set to `require` in connection string

### Permission Issues

If you see permission errors:
1. Verify database user has ALTER TABLE privileges
2. Check that user can CREATE INDEX

### Column Already Exists

This is normal! Migrations check for existence and skip if already present.

## Creating New Migrations

When creating a new migration:

1. **Number sequentially**: Use next available number (002, 003, etc.)
2. **Descriptive name**: Clearly indicate what the migration does
3. **Include checks**: Always check if changes already exist
4. **Add logging**: Log each step for visibility
5. **Handle errors**: Rollback on failure, provide clear error messages
6. **Verify results**: Query database to confirm changes

### Migration Template

```python
#!/usr/bin/env python3
"""
Migration: <Description>

<Detailed explanation of what this migration does>
"""

import os
import sys
from datetime import datetime

import psycopg2
from dotenv import load_dotenv


def log(message: str) -> None:
    """Log migration progress with timestamp."""
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}")


def run_migration(database_url: str) -> None:
    """Execute the migration."""
    log("Starting migration: <Description>")

    conn = None
    try:
        conn = psycopg2.connect(database_url)
        conn.autocommit = False
        cursor = conn.cursor()

        # Your migration logic here

        conn.commit()
        log("✓ Migration completed successfully")

        cursor.close()

    except psycopg2.Error as e:
        if conn:
            conn.rollback()
        log(f"✗ Migration failed: {e}")
        sys.exit(1)

    finally:
        if conn:
            conn.close()


def main():
    """Main entry point."""
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")

    if os.path.exists(env_path):
        load_dotenv(env_path)

    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        log("✗ ERROR: DATABASE_URL not found in environment")
        sys.exit(1)

    run_migration(database_url)


if __name__ == "__main__":
    main()
```

## Database Schema

After running all migrations, the tasks table schema should be:

```sql
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    description VARCHAR(2000),
    completed BOOLEAN NOT NULL DEFAULT FALSE,
    user_id VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_user_id_id ON tasks(user_id, id);
```

## Support

For issues or questions about migrations:
1. Check migration logs for error details
2. Verify database connection and permissions
3. Review migration script for idempotency checks
4. Consult backend/README.md for database setup instructions
