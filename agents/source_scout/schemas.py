"""Source Scout Schemas - Data models for source discovery."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from enum import Enum


class ExpertiseLevel(Enum):
    LEADING = "leading"
    ESTABLISHED = "established"
    EMERGING = "emerging"
    UNKNOWN = "unknown"


@dataclass
class SourceCredibility:
    """Credibility assessment with full breakdown."""
    overall_score: float
    confidence: float
    dimension_scores: dict[str, float]
    feature_contributions: list[dict[str, Any]]
    evidence_links: list[str]
    uncertainty_reasons: list[str]
    
    def get_explanation(self) -> str:
        lines = [f"Credibility Score: {self.overall_score:.2f} (confidence: {self.confidence:.2f})"]
        lines.append("\nDimension Breakdown:")
        for dim, score in self.dimension_scores.items():
            lines.append(f"  {dim}: {score:.2f}")
        if self.uncertainty_reasons:
            lines.append("\n⚠️ Uncertainty Factors:")
            for reason in self.uncertainty_reasons:
                lines.append(f"  - {reason}")
        return "\n".join(lines)


@dataclass
class TopicalRelevance:
    """Relevance assessment for a topic."""
    score: float
    matched_keywords: list[str]
    matched_topics: list[str]
    semantic_similarity: float
    explanation: str


@dataclass
class Source:
    """A vetted source with full provenance."""
    source_id: str
    name: str
    orcid: str | None
    current_affiliation: str | None
    expertise_areas: list[str]
    expertise_level: ExpertiseLevel
    publication_count: int
    citation_count: int
    h_index: int | None
    credibility: SourceCredibility
    relevance: TopicalRelevance
    contact_info: dict[str, str]
    evidence_urls: list[str]
    last_updated: datetime = field(default_factory=datetime.utcnow)
    raw_data: dict[str, Any] = field(default_factory=dict)
    
    @property
    def combined_score(self) -> float:
        return (self.credibility.overall_score * 0.6 + self.relevance.score * 0.4)
    
    def get_explanation(self) -> str:
        lines = [
            f"## {self.name}",
            f"**Expertise Level**: {self.expertise_level.value.title()}",
            f"**Affiliation**: {self.current_affiliation or 'Unknown'}",
            f"**Publications**: {self.publication_count} | **Citations**: {self.citation_count}",
            "",
            "### Credibility Assessment",
            self.credibility.get_explanation(),
            "",
            "### Topical Relevance",
            f"Score: {self.relevance.score:.2f}",
            self.relevance.explanation,
            "",
            "### Evidence",
        ]
        for url in self.evidence_urls[:5]:
            lines.append(f"- {url}")
        return "\n".join(lines)


@dataclass
class SourceSearchRequest:
    """Request for source discovery."""
    topic: str
    expertise_domains: list[str] = field(default_factory=list)
    geographic_focus: str | None = None
    min_publications: int = 3
    min_citations: int = 5
    max_results: int = 20
    include_emerging: bool = True


@dataclass
class SourceSearchResult:
    """Result of source discovery."""
    request: SourceSearchRequest
    sources: list[Source]
    total_candidates: int
    processing_time_ms: float
    data_sources_used: list[str]
    search_timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def get_summary(self) -> str:
        lines = [
            f"# Source Search Results",
            f"**Query**: {self.request.topic}",
            f"**Results**: {len(self.sources)} sources from {self.total_candidates} candidates",
            f"**Sources Used**: {', '.join(self.data_sources_used)}",
            "",
        ]
        for i, source in enumerate(self.sources[:10], 1):
            lines.append(f"{i}. **{source.name}** - Score: {source.combined_score:.2f}")
            lines.append(f"   {source.current_affiliation or 'Unknown affiliation'}")
        return "\n".join(lines)
