from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from src.fnma_sentiment_analysis.LanguageModels.bootstrap import bootstrap


def get_sqlite_saver() -> BaseCheckpointSaver:
    """Initialize and return a SQLite saver instance."""
    return AsyncSqliteSaver.from_conn_string(bootstrap.SQLITE_DB_PATH)
