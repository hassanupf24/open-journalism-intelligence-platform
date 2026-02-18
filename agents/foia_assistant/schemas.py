"""FOIA Assistant Schemas."""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any


class RequestStatus(Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    ACKNOWLEDGED = "acknowledged"
    PROCESSING = "processing"
    PARTIAL_RESPONSE = "partial_response"
    COMPLETE = "complete"
    APPEALED = "appealed"
    CLOSED = "closed"


class Jurisdiction(Enum):
    FEDERAL = "federal"
    STATE = "state"
    LOCAL = "local"


@dataclass
class Agency:
    name: str
    jurisdiction: Jurisdiction
    foia_email: str | None = None
    foia_portal: str | None = None
    response_days: int = 20


@dataclass
class FOIARequest:
    request_id: str
    subject: str
    agency: Agency
    status: RequestStatus
    draft_letter: str
    records_requested: list[str]
    date_range: tuple[datetime, datetime] | None
    submitted_date: datetime | None = None
    response_due: datetime | None = None
    last_updated: datetime = field(default_factory=datetime.utcnow)
    timeline: list[dict] = field(default_factory=list)
    documents_received: list[str] = field(default_factory=list)
    
    def days_until_due(self) -> int | None:
        if self.response_due:
            return (self.response_due - datetime.utcnow()).days
        return None
    
    def add_event(self, event: str, details: str = ""):
        self.timeline.append({
            "timestamp": datetime.utcnow().isoformat(),
            "event": event,
            "details": details,
        })
        self.last_updated = datetime.utcnow()


@dataclass
class FOIATemplate:
    jurisdiction: Jurisdiction
    template_text: str
    required_fields: list[str]
    statute_reference: str
