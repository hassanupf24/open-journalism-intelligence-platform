"""Legal Radar Schemas - Data models for legal monitoring."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class CaseType(Enum):
    CIVIL = "civil"
    CRIMINAL = "criminal"
    REGULATORY = "regulatory"
    CONSTITUTIONAL = "constitutional"
    ENVIRONMENTAL = "environmental"


class CaseStatus(Enum):
    FILED = "filed"
    PENDING = "pending"
    HEARING_SCHEDULED = "hearing_scheduled"
    DECIDED = "decided"
    APPEALED = "appealed"
    CLOSED = "closed"


@dataclass
class LegalCase:
    """A tracked legal case."""
    case_id: str
    title: str
    case_type: CaseType
    status: CaseStatus
    court: str
    parties: list[str]
    filing_date: datetime | None = None
    summary: str = ""
    relevance_score: float = 0.5
    source_url: str = ""


@dataclass
class CaseUpdate:
    """An update to a tracked case."""
    case_id: str
    update_type: str
    description: str
    update_date: datetime
    source_url: str = ""


@dataclass
class LegalTrend:
    """A detected trend in legal filings."""
    trend_type: str
    description: str
    case_count: int
    affected_entities: list[str]
    significance: float
    time_period: str


@dataclass
class LegalMonitorReport:
    """Summary report of legal monitoring."""
    watched_entities: list[str]
    watched_cases: list[str]
    active_cases: list[LegalCase]
    recent_updates: list[CaseUpdate]
    trends: list[LegalTrend]
    report_date: datetime = field(default_factory=datetime.utcnow)

    def get_summary(self) -> str:
        lines = [
            f"Legal Monitor Report - {self.report_date.strftime('%Y-%m-%d')}",
            f"Watched entities: {len(self.watched_entities)}",
            f"Active cases: {len(self.active_cases)}",
            f"Recent updates: {len(self.recent_updates)}",
            f"Trends detected: {len(self.trends)}",
        ]
        return "\n".join(lines)
