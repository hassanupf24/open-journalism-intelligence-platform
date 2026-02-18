"""Ethics & Bias Auditor Schemas - Data models for content auditing."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class IssueSeverity(Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class IssueCategory(Enum):
    LOADED_LANGUAGE = "loaded_language"
    INSUFFICIENT_SOURCING = "insufficient_sourcing"
    PERSPECTIVE_IMBALANCE = "perspective_imbalance"
    DEMOGRAPHIC_BIAS = "demographic_bias"
    FRAMING_BIAS = "framing_bias"
    OMISSION = "omission"
    SENSATIONALISM = "sensationalism"


@dataclass
class BiasIssue:
    """A specific bias or ethical issue found in content."""
    issue_type: IssueCategory
    severity: IssueSeverity
    description: str
    location: str
    suggestion: str
    evidence: str = ""


@dataclass
class StakeholderAnalysis:
    """Analysis of stakeholder representation in content."""
    stakeholder: str
    mention_count: int
    sentiment: str  # positive, negative, neutral
    quote_count: int
    representation_score: float  # 0-1


@dataclass
class AuditResult:
    """Complete audit result with scores and recommendations."""
    overall_score: float
    source_diversity_score: float
    perspective_balance_score: float
    language_neutrality_score: float
    issues: list[BiasIssue]
    stakeholders: list[StakeholderAnalysis]
    recommendations: list[str]
    audited_word_count: int
    audited_at: datetime = field(default_factory=datetime.utcnow)

    def get_summary(self) -> str:
        lines = [
            f"Ethics & Bias Audit - Score: {self.overall_score:.2f}/1.00",
            f"Source Diversity: {self.source_diversity_score:.2f}",
            f"Perspective Balance: {self.perspective_balance_score:.2f}",
            f"Language Neutrality: {self.language_neutrality_score:.2f}",
            f"Issues Found: {len(self.issues)}",
            f"Word Count: {self.audited_word_count}",
        ]
        if self.recommendations:
            lines.append("\nRecommendations:")
            for rec in self.recommendations:
                lines.append(f"  • {rec}")
        return "\n".join(lines)
