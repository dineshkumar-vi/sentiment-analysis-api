"""
Database models using SQLAlchemy for PostgreSQL.
"""
from sqlalchemy import Column, String, Text, DateTime, Integer, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

Base = declarative_base()


class Project(Base):
    """
    Project table to store project information including documentation files.
    """
    __tablename__ = 'projects'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    github_url = Column(String(512), nullable=True)  # GitHub repository URL
    session_id = Column(String(255), nullable=True, unique=True)  # Chat session/thread ID
    business_context = Column(Text, nullable=True)  # MD content
    technical_document = Column(Text, nullable=True)  # MD content
    architecture_document = Column(Text, nullable=True)  # MD content
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self):
        """Convert project to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'github_url': self.github_url,
            'session_id': self.session_id,
            'business_context': self.business_context,
            'technical_document': self.technical_document,
            'architecture_document': self.architecture_document,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f"<Project(id={self.id}, name='{self.name}')>"


# Database connection configuration
def get_database_url():
    """
    Get database URL from environment or use default.

    Default connects to local PostgreSQL:
    - Host: localhost
    - Port: 5432
    - Database: fnma_sentiment_analysis
    - User: postgres (default)
    - Password: postgres (default)

    Override with DATABASE_URL environment variable.
    """
    return os.getenv(
        'DATABASE_URL',
        'postgresql://postgres:Test12345@localhost:5432/postgres'
    )


def get_engine():
    """Get database engine."""
    database_url = get_database_url()
    engine = create_engine(database_url, echo=True)
    return engine


def init_db():
    """
    Initialize database and create all tables.

    Run this to create the projects table in PostgreSQL.
    """
    engine = get_engine()
    Base.metadata.create_all(engine)
    print("Database tables created successfully!")
    return engine


def get_session():
    """Get database session."""
    engine = get_engine()
    Session = sessionmaker(bind=engine)
    return Session()


def drop_all_tables():
    """Drop all tables (use with caution!)."""
    engine = get_engine()
    Base.metadata.drop_all(engine)
    print("All tables dropped!")