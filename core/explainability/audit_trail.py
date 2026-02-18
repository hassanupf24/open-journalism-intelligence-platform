"""
Audit Trail - Immutable logging of all processing steps.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any
import hashlib
import json
from pathlib import Path


class AuditLevel(Enum):
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class AuditCategory(Enum):
    DATA_INGESTION = "data_ingestion"
    PROCESSING = "processing"
    SCORING = "scoring"
    OUTPUT = "output"


@dataclass
class AuditEntry:
    """An immutable audit log entry."""
    entry_id: str
    timestamp: datetime
    agent_name: str
    operation: str
    category: AuditCategory
    level: AuditLevel
    input_summary: str
    output_summary: str
    duration_ms: float
    metadata: dict[str, Any]
    previous_hash: str
    entry_hash: str = ""
    
    def __post_init__(self):
        if not self.entry_hash:
            self.entry_hash = self._compute_hash()
    
    def _compute_hash(self) -> str:
        content = f"{self.entry_id}|{self.timestamp.isoformat()}|{self.operation}|{self.previous_hash}"
        return hashlib.sha256(content.encode()).hexdigest()
    
    def to_dict(self) -> dict[str, Any]:
        return {
            "entry_id": self.entry_id,
            "timestamp": self.timestamp.isoformat(),
            "agent_name": self.agent_name,
            "operation": self.operation,
            "category": self.category.value,
            "level": self.level.value,
            "duration_ms": self.duration_ms,
            "entry_hash": self.entry_hash,
        }


class AuditTrail:
    """Immutable audit trail with hash chain integrity."""
    
    GENESIS_HASH = "0" * 64
    
    def __init__(self, agent_name: str, storage_path: Path | None = None):
        self.agent_name = agent_name
        self.storage_path = storage_path
        self._entries: list[AuditEntry] = []
        self._entry_counter = 0
        self._last_hash = self.GENESIS_HASH
    
    def log(self, operation: str, category: AuditCategory,
            level: AuditLevel = AuditLevel.INFO, input_summary: str = "",
            output_summary: str = "", duration_ms: float = 0.0,
            metadata: dict | None = None) -> AuditEntry:
        self._entry_counter += 1
        entry = AuditEntry(
            entry_id=f"audit_{self._entry_counter:08d}",
            timestamp=datetime.utcnow(),
            agent_name=self.agent_name,
            operation=operation, category=category, level=level,
            input_summary=input_summary, output_summary=output_summary,
            duration_ms=duration_ms, metadata=metadata or {},
            previous_hash=self._last_hash,
        )
        self._entries.append(entry)
        self._last_hash = entry.entry_hash
        return entry
    
    def verify_integrity(self) -> tuple[bool, list[str]]:
        issues = []
        for i, entry in enumerate(self._entries):
            if i > 0 and entry.previous_hash != self._entries[i-1].entry_hash:
                issues.append(f"Broken chain at {entry.entry_id}")
        return len(issues) == 0, issues
    
    def __len__(self) -> int:
        return len(self._entries)
