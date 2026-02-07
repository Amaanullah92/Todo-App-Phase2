"""
Verify User table migration was successful.

This script checks:
1. Users table exists
2. Users table has correct columns
3. Foreign key constraint exists on tasks.user_id
4. Existing user records
"""

import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy import create_engine, inspect, text
from backend.src.database.connection import create_db_engine


def verify_migration():
    """Verify the User table migration was successful."""
    print("=" * 60)
    print("User Table Migration Verification")
    print("=" * 60)

    try:
        engine = create_db_engine()
        inspector = inspect(engine)

        # Check 1: Users table exists
        print("\n[1/5] Checking if users table exists...")
        tables = inspector.get_table_names()
        if 'users' in tables:
            print("✓ Users table exists")
        else:
            print("✗ Users table NOT found")
            return False

        # Check 2: Users table columns
        print("\n[2/5] Checking users table columns...")
        columns = inspector.get_columns('users')
        column_names = [col['name'] for col in columns]
        expected_columns = ['id', 'email', 'created_at', 'last_seen', 'is_active']

        for col in expected_columns:
            if col in column_names:
                print(f"  ✓ Column '{col}' exists")
            else:
                print(f"  ✗ Column '{col}' missing")
                return False

        # Check 3: Foreign key constraint
        print("\n[3/5] Checking foreign key constraint...")
        foreign_keys = inspector.get_foreign_keys('tasks')
        fk_found = False
        for fk in foreign_keys:
            if fk['referred_table'] == 'users' and 'user_id' in fk['constrained_columns']:
                print(f"  ✓ Foreign key constraint exists: {fk['name']}")
                print(f"    - Constrained columns: {fk['constrained_columns']}")
                print(f"    - Referred table: {fk['referred_table']}")
                print(f"    - Referred columns: {fk['referred_columns']}")
                print(f"    - On delete: {fk.get('ondelete', 'N/A')}")
                fk_found = True
                break

        if not fk_found:
            print("  ✗ Foreign key constraint NOT found")
            return False

        # Check 4: Indexes
        print("\n[4/5] Checking indexes...")
        indexes = inspector.get_indexes('users')
        email_index_found = False
        for idx in indexes:
            if 'email' in idx['column_names']:
                print(f"  ✓ Email index exists: {idx['name']}")
                email_index_found = True

        if not email_index_found:
            print("  ⚠ Email index not found (optional)")

        # Check 5: Existing user records
        print("\n[5/5] Checking existing user records...")
        with engine.connect() as conn:
            result = conn.execute(text("SELECT id, email, created_at, last_seen, is_active FROM users"))
            users = result.fetchall()

            if users:
                print(f"  ✓ Found {len(users)} user(s) in database:")
                for user in users:
                    print(f"    - ID: {user[0]}, Email: {user[1]}, Active: {user[4]}")
            else:
                print("  ℹ No users found yet (will be created on first authentication)")

        print("\n" + "=" * 60)
        print("✓ Migration verification PASSED")
        print("=" * 60)
        print("\nDatabase schema is correct!")
        print("\nNext steps:")
        print("1. Restart your FastAPI server")
        print("2. Test authentication with a JWT token")
        print("3. Verify users are created automatically on first login")

        engine.dispose()
        return True

    except Exception as e:
        print(f"\n✗ Verification failed: {e}", file=sys.stderr)
        return False


if __name__ == "__main__":
    # Load environment variables from .env file
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        print("Warning: python-dotenv not installed. Using system environment variables.")

    success = verify_migration()
    sys.exit(0 if success else 1)
