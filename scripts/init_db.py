"""
Script to initialize the PostgreSQL database and create tables.

Prerequisites:
1. PostgreSQL must be installed and running
2. Database 'fnma_sentiment_analysis' must exist

To create the database in PostgreSQL, run:
    createdb fnma_sentiment_analysis

Or in psql:
    CREATE DATABASE fnma_sentiment_analysis;

Then run this script:
    python scripts/init_db.py
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.fnma_sentiment_analysis.Data.db_models import init_db, get_database_url



def main():
    """Initialize the database and create all tables."""
    print("=" * 60)
    print("Database Initialization Script")
    print("=" * 60)
    print(f"\nDatabase URL: {get_database_url()}")
    print("\nCreating tables...")

    try:
        engine = init_db()
        print("\n✓ Database initialized successfully!")
        print("\nTables created:")
        print("  - projects")
        print("\nYou can now start using the application.")
    except Exception as e:
        print(f"\n✗ Error initializing database: {e}")
        print("\nMake sure:")
        print("  1. PostgreSQL is running")
        print("  2. Database 'fnma_sentiment_analysis' exists")
        print("  3. Database credentials are correct")
        print("\nTo create the database, run:")
        print("  createdb fnma_sentiment_analysis")
        sys.exit(1)


if __name__ == "__main__":
    main()