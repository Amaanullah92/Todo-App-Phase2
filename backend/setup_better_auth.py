#!/usr/bin/env python3
"""
Setup Better Auth database tables in Neon PostgreSQL.
This script creates the necessary tables for Better Auth to function.
"""

import os
import sys
import psycopg2
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def setup_better_auth_tables():
    """Create Better Auth tables in the database."""

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        print("❌ ERROR: DATABASE_URL environment variable not set")
        sys.exit(1)

    print("🔗 Connecting to Neon database...")

    try:
        # Connect to database
        conn = psycopg2.connect(database_url)
        cursor = conn.cursor()

        print("✅ Connected successfully!")
        print("📋 Creating Better Auth tables...")

        # Read SQL file
        sql_file_path = "../frontend/better-auth-schema.sql"
        with open(sql_file_path, 'r') as f:
            sql_script = f.read()

        # Execute SQL
        cursor.execute(sql_script)
        conn.commit()

        print("✅ Better Auth tables created successfully!")

        # Verify tables were created
        cursor.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_name IN ('user', 'session', 'account', 'verification')
            ORDER BY table_name;
        """)

        tables = cursor.fetchall()
        print(f"\n📊 Created tables:")
        for table in tables:
            print(f"   ✓ {table[0]}")

        cursor.close()
        conn.close()

        print("\n🎉 Setup complete! You can now start the frontend.")

    except psycopg2.Error as e:
        print(f"❌ Database error: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print(f"❌ SQL file not found: {sql_file_path}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    setup_better_auth_tables()
