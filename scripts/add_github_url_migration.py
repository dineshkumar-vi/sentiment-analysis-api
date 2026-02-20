"""
Migration script to add github_url column to projects table.

Run this script to add the github_url column to existing projects table.
"""
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from sqlalchemy import text
from fnma_code_agent.Data.db_models import get_engine


def main():
    """Add github_url column to projects table."""
    print("=" * 60)
    print("Database Migration: Add github_url to projects table")
    print("=" * 60)

    try:
        engine = get_engine()

        with engine.connect() as connection:
            # Check if column already exists
            result = connection.execute(text("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name='projects' AND column_name='github_url'
            """))

            if result.fetchone():
                print("\n✓ Column 'github_url' already exists. No migration needed.")
                return

            # Add github_url column
            print("\nAdding 'github_url' column...")
            connection.execute(text("""
                ALTER TABLE projects
                ADD COLUMN github_url VARCHAR(512)
            """))
            connection.commit()

            print("\n✓ Migration completed successfully!")
            print("  - Added column: github_url VARCHAR(512)")

    except Exception as e:
        print(f"\n✗ Migration failed: {e}")
        print("\nIf the column already exists, you can ignore this error.")
        sys.exit(1)


if __name__ == "__main__":
    main()