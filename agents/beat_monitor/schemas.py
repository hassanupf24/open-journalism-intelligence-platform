"""Beat Monitor Schemas."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class AlertPriority(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class RuleType(Enum):
    KEYWORD = "keyword"
    ENTITY = "entity"
    DOCUMENT_TYPE = "document_type"
    REGEX = "regex"


@dataclass
class AlertRule:
    rule_id: str
    rule_type: RuleType
    pattern: str
    priority: AlertPriority = AlertPriority.MEDIUM
    enabled: bool = True


@dataclass
class Monitor:
    monitor_id: str
    name: str
    sources: list[str]
    rules: list[AlertRule]
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_checked: datetime | None = None
    active: bool = True


@dataclass
class Alert:
    alert_id: str
    monitor_id: str
    priority: AlertPriority
    title: str
    summary: str
    source_url: str
    matched_rules: list[str]
    document_type: str
    published_at: datetime
    detected_at: datetime = field(default_factory=datetime.utcnow)
    acknowledged: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)
    
    def get_summary(self) -> str:
        icon = {"critical": "🚨", "high": "⚠️", "medium": "📢", "low": "ℹ️"}
        return f"{icon.get(self.priority.value, '•')} [{self.priority.value.upper()}] {self.title}"
