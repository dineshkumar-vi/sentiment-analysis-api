from langgraph.checkpoint.base import BaseCheckpointSaver

from src.fnma_sentiment_analysis.LanguageModels.bootstrap import DatabaseType, bootstrap
from src.fnma_sentiment_analysis.CheckPointer.postgres import get_postgres_saver
from src.fnma_sentiment_analysis.CheckPointer.sqlite import get_sqlite_saver


def initialize_database() -> BaseCheckpointSaver:
    """
    Initialize the appropriate database CheckPointer based on configuration.
    Returns an initialized AsyncCheckpointer instance.
    """
    if bootstrap.DATABASE_TYPE == DatabaseType.POSTGRES:
        return get_postgres_saver()
    else:  # Default to SQLite
        return get_sqlite_saver()


__all__ = ["initialize_database"]
