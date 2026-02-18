"""Local News Gap Finder Schemas."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class GapType(Enum):
    EDUCATION = "education"
    HEALTHCARE = "healthcare"
    ENVIRONMENT = "environment"
    INFRASTRUCTURE = "infrastructure"
    GOVERNMENT = "government"
    ECONOMY = "economy"
    PUBLIC_SAFETY = "public_safety"
    HOUSING = "housing"


@dataclass
class CoverageGap:
    """An identified gap in local news coverage."""
    gap_id: str
    location: str
    gap_type: GapType
    severity_score: float
    population_affected: int
    relevant_issues: list[str]
    story_opportunities: list[str]
    data_sources: list[str] = field(default_factory=list)
    evidence: dict[str, Any] = field(default_factory=dict)


@dataclass
class RegionAnalysis:
    """Complete analysis of a region's news coverage."""
    region: str
    gaps: list[CoverageGap]
    total_population: int
    coverage_score: float
    top_issues: list[str]
    analyzed_at: datetime = field(default_factory=datetime.utcnow)

    def get_summary(self) -> str:
        lines = [
            f"Region Analysis: {self.region}",
            f"Coverage Score: {self.coverage_score:.2f}",
            f"Gaps Found: {len(self.gaps)}",
            f"Population: {self.total_population:,}",
            f"Top Issues: {', '.join(self.top_issues[:5])}",
        ]
        return "\n".join(lines)
