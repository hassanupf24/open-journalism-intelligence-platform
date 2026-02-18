"""Whistleblower Intake Schemas - Data models for secure tip intake."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class SubmissionStatus(Enum):
    RECEIVED = "received"
    ACKNOWLEDGED = "acknowledged"
    UNDER_REVIEW = "under_review"
    VERIFIED = "verified"
    ARCHIVED = "archived"


class TipPriority(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class TipCategory(Enum):
    FRAUD = "fraud"
    CORRUPTION = "corruption"
    SAFETY = "safety"
    ENVIRONMENTAL = "environmental"
    DISCRIMINATION = "discrimination"
    OTHER = "other"


@dataclass
class SecureSubmission:
    """A securely received whistleblower submission."""
    submission_id: str
    content_hash: str
    encrypted: bool
    metadata_stripped: bool
    received_at: datetime
    word_count: int
    status: SubmissionStatus = SubmissionStatus.RECEIVED
    priority: TipPriority = TipPriority.MEDIUM
    category: TipCategory = TipCategory.OTHER
    verification_hash: str = ""


@dataclass
class SubmissionAcknowledgment:
    """Acknowledgment returned to submitter."""
    submission_id: str
    receipt_code: str
    received_at: datetime
    content_hash: str
    status: SubmissionStatus


@dataclass
class IntakeReport:
    """Summary report of intake activity."""
    total_submissions: int
    by_status: dict[str, int]
    by_priority: dict[str, int]
    by_category: dict[str, int]
    oldest_unreviewed: datetime | None
    report_generated_at: datetime = field(default_factory=datetime.utcnow)

    def get_summary(self) -> str:
        lines = [
            f"Intake Report - {self.report_generated_at.strftime('%Y-%m-%d')}",
            f"Total submissions: {self.total_submissions}",
            "\nBy Status:",
        ]
        for status, count in self.by_status.items():
            lines.append(f"  {status}: {count}")
        lines.append("\nBy Priority:")
        for priority, count in self.by_priority.items():
            lines.append(f"  {priority}: {count}")
        return "\n".join(lines)
