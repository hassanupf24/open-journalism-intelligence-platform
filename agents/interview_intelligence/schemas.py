"""Interview Intelligence Schemas - Data models for interview preparation."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class QuestionType(Enum):
    OPEN_ENDED = "open_ended"
    ACCOUNTABILITY = "accountability"
    CLARIFICATION = "clarification"
    FOLLOW_UP = "follow_up"
    TIMELINE = "timeline"


@dataclass
class InterviewQuestion:
    """A prepared interview question with context."""
    question: str
    topic: str
    priority: int
    background: str
    question_type: QuestionType = QuestionType.OPEN_ENDED
    follow_ups: list[str] = field(default_factory=list)
    evidence_links: list[str] = field(default_factory=list)


@dataclass
class TimelineEvent:
    """An event in a subject's timeline."""
    date: datetime | str
    description: str
    source: str
    significance: float = 0.5
    verified: bool = False


@dataclass
class Contradiction:
    """A detected contradiction in subject's statements/records."""
    statement_1: str
    source_1: str
    statement_2: str
    source_2: str
    description: str
    severity: float = 0.5


@dataclass
class InterviewBrief:
    """Complete interview preparation brief."""
    subject_name: str
    subject_background: str
    questions: list[InterviewQuestion]
    key_topics: list[str]
    timeline: list[TimelineEvent]
    potential_contradictions: list[Contradiction]
    sources_used: list[str]
    generated_at: datetime = field(default_factory=datetime.utcnow)

    def get_summary(self) -> str:
        lines = [
            f"Interview Brief: {self.subject_name}",
            f"Questions: {len(self.questions)}",
            f"Key Topics: {', '.join(self.key_topics)}",
            f"Timeline Events: {len(self.timeline)}",
            f"Potential Contradictions: {len(self.potential_contradictions)}",
        ]
        return "\n".join(lines)
