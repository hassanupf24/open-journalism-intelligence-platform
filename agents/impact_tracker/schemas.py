"""Impact Tracker Schemas - Data models for measuring story impact."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class ImpactType(Enum):
    POLICY_CHANGE = "policy_change"
    INVESTIGATION_LAUNCHED = "investigation_launched"
    RESIGNATION = "resignation"
    LEGAL_ACTION = "legal_action"
    PUBLIC_AWARENESS = "public_awareness"
    REFORM = "reform"
    CORRECTION = "correction"


class ImpactLevel(Enum):
    TRANSFORMATIVE = "transformative"
    SIGNIFICANT = "significant"
    MODERATE = "moderate"
    MINOR = "minor"


@dataclass
class ImpactEvent:
    """A measurable impact event resulting from a story."""
    event_id: str
    story_id: str
    impact_type: ImpactType
    impact_level: ImpactLevel
    description: str
    date_observed: datetime
    evidence_urls: list[str] = field(default_factory=list)
    verified: bool = False
    attribution_confidence: float = 0.5


@dataclass
class StoryImpactReport:
    """Impact report for a particular story."""
    story_id: str
    story_title: str
    published_date: datetime
    impact_events: list[ImpactEvent]
    overall_impact_score: float
    reach_metrics: dict[str, int] = field(default_factory=dict)
    timeline: list[dict] = field(default_factory=list)
    report_date: datetime = field(default_factory=datetime.utcnow)

    def get_summary(self) -> str:
        lines = [
            f"Impact Report: {self.story_title}",
            f"Published: {self.published_date.strftime('%Y-%m-%d')}",
            f"Impact Score: {self.overall_impact_score:.2f}",
            f"Impact Events: {len(self.impact_events)}",
        ]
        for event in self.impact_events:
            lines.append(f"  • [{event.impact_level.value}] {event.impact_type.value}: {event.description[:80]}")
        return "\n".join(lines)


@dataclass
class PortfolioImpact:
    """Aggregate impact across a portfolio of stories."""
    total_stories: int
    total_impact_events: int
    by_type: dict[str, int]
    by_level: dict[str, int]
    average_score: float
    top_stories: list[str]
    period_start: datetime
    period_end: datetime
