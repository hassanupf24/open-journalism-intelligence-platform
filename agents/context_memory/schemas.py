"""Context Memory Schemas - Data models for persistent investigation context."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class ContextType(Enum):
    INVESTIGATION = "investigation"
    ENTITY = "entity"
    DOCUMENT = "document"
    LEAD = "lead"
    NOTE = "note"
    CONNECTION = "connection"


@dataclass
class ContextEntry:
    """A single context entry in investigation memory."""
    entry_id: str
    context_type: ContextType
    title: str
    content: str
    tags: list[str]
    related_entries: list[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    source_agent: str = ""
    importance: float = 0.5


@dataclass
class InvestigationContext:
    """Complete context for an investigation."""
    investigation_id: str
    title: str
    entries: list[ContextEntry]
    summary: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_updated: datetime = field(default_factory=datetime.utcnow)
    status: str = "active"

    def get_summary(self) -> str:
        lines = [
            f"Investigation: {self.title}",
            f"Entries: {len(self.entries)}",
            f"Status: {self.status}",
            f"Last Updated: {self.last_updated.isoformat()}",
        ]
        return "\n".join(lines)


@dataclass
class SearchResult:
    """Result from context memory search."""
    entry: ContextEntry
    relevance_score: float
    matched_on: str  # "title", "content", "tag"
