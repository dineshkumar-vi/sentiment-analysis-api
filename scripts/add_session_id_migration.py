"""
Migration script to add session_id column to projects table.

Run this script to add the session_id column to existing projects table.
"""
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from sqlalchemy import text
from fnma_code_agent.Data.db_models import get_engine


def main():
    """Add session_id column to projects table."""
    print("=" * 60)
    print("Database Migration: Add session_id to projects table")
    print("=" * 60)

    try:
        engine = get_engine()

        with engine.connect() as connection:
            # Check if column already exists
            result = connection.execute(text("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name='projects' AND column_name='session_id'
            """))

            if result.fetchone():
                print("\n✓ Column 'session_id' already exists. No migration needed.")
                return

            # Add session_id column
            print("\nAdding 'session_id' column...")
            connection.execute(text("""
                ALTER TABLE projects
                ADD COLUMN session_id VARCHAR(255) UNIQUE
            """))
            connection.commit()

            print("\n✓ Migration completed successfully!")
            print("  - Added column: session_id VARCHAR(255) UNIQUE")

    except Exception as e:
        print(f"\n✗ Migration failed: {e}")
        print("\nIf the column already exists, you can ignore this error.")
        sys.exit(1)


if __name__ == "__main__":
    main()