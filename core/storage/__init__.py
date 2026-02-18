"""Storage Module - Data persistence layer."""

from core.storage.database import Database, get_db
from core.storage.document_store import DocumentStore

__all__ = ["Database", "get_db", "DocumentStore"]
