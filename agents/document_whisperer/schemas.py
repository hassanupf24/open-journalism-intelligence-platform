"""Document Whisperer Schemas."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from enum import Enum


class DocumentType(Enum):
    PDF = "pdf"
    IMAGE = "image"
    WORD = "word"
    TEXT = "text"
    UNKNOWN = "unknown"


@dataclass
class ExtractedEntity:
    text: str
    entity_type: str
    confidence: float
    page: int | None = None
    bbox: tuple[int, int, int, int] | None = None


@dataclass
class ProcessedDocument:
    doc_id: str
    original_filename: str
    doc_type: DocumentType
    page_count: int
    extracted_text: str
    summary: str
    entities: list[ExtractedEntity]
    metadata_stripped: bool
    stripped_metadata: list[str]
    content_hash: str
    processed_at: datetime = field(default_factory=datetime.utcnow)
    provenance: dict[str, Any] = field(default_factory=dict)
    
    def get_summary(self) -> str:
        return f"Document: {self.original_filename}\nPages: {self.page_count}\nEntities: {len(self.entities)}\n\n{self.summary}"
