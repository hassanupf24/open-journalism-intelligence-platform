"""Impact Tracker Pipeline - Measure story impact."""

from datetime import datetime
import uuid

from loguru import logger
from core.explainability import AuditTrail, AuditCategory
from agents.impact_tracker.schemas import (
    ImpactEvent, StoryImpactReport, PortfolioImpact,
    ImpactType, ImpactLevel,
)


IMPACT_WEIGHTS = {
    ImpactType.POLICY_CHANGE: 1.0,
    ImpactType.INVESTIGATION_LAUNCHED: 0.9,
    ImpactType.RESIGNATION: 0.8,
    ImpactType.LEGAL_ACTION: 0.8,
    ImpactType.REFORM: 0.7,
    ImpactType.PUBLIC_AWARENESS: 0.5,
    ImpactType.CORRECTION: 0.4,
}

LEVEL_MULTIPLIER = {
    ImpactLevel.TRANSFORMATIVE: 2.0,
    ImpactLevel.SIGNIFICANT: 1.5,
    ImpactLevel.MODERATE: 1.0,
    ImpactLevel.MINOR: 0.5,
}


class ImpactScorer:
    """Score the impact of stories based on measurable outcomes."""

    def score(self, events: list[ImpactEvent]) -> float:
        if not events:
            return 0.0

        total = 0.0
        for event in events:
            weight = IMPACT_WEIGHTS.get(event.impact_type, 0.5)
            multiplier = LEVEL_MULTIPLIER.get(event.impact_level, 1.0)
            confidence = event.attribution_confidence
            total += weight * multiplier * confidence

        return min(1.0, total / (len(events) + 1))


class ImpactDetector:
    """Detect impact events through monitoring."""

    IMPACT_KEYWORDS = {
        ImpactType.POLICY_CHANGE: ["policy change", "new regulation", "law passed", "ordinance"],
        ImpactType.INVESTIGATION_LAUNCHED: ["investigation opened", "probe", "inquiry launched"],
        ImpactType.RESIGNATION: ["resigned", "stepped down", "fired", "terminated"],
        ImpactType.LEGAL_ACTION: ["lawsuit filed", "charges", "indictment", "settlement"],
        ImpactType.REFORM: ["reform", "overhaul", "restructured"],
        ImpactType.PUBLIC_AWARENESS: ["viral", "trending", "public outcry", "awareness"],
        ImpactType.CORRECTION: ["correction", "retraction", "apology"],
    }

    def detect_from_text(self, text: str, story_id: str) -> list[ImpactEvent]:
        """Detect impact events from monitoring text."""
        events = []
        text_lower = text.lower()

        for impact_type, keywords in self.IMPACT_KEYWORDS.items():
            for kw in keywords:
                if kw in text_lower:
                    events.append(ImpactEvent(
                        event_id=str(uuid.uuid4())[:8],
                        story_id=story_id,
                        impact_type=impact_type,
                        impact_level=ImpactLevel.MODERATE,
                        description=f"Detected '{kw}' signal",
                        date_observed=datetime.utcnow(),
                        attribution_confidence=0.5,
                    ))
                    break  # One event per type

        return events


class ImpactTrackerPipeline:
    """Full impact tracking pipeline."""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.scorer = ImpactScorer()
        self.detector = ImpactDetector()
        self.audit = AuditTrail("impact_tracker")
        self.stories: dict[str, StoryImpactReport] = {}

    async def register_story(self, story_title: str,
                             published_date: datetime = None) -> StoryImpactReport:
        """Register a story for impact tracking."""
        story_id = str(uuid.uuid4())[:8]
        report = StoryImpactReport(
            story_id=story_id,
            story_title=story_title,
            published_date=published_date or datetime.utcnow(),
            impact_events=[],
            overall_impact_score=0.0,
        )
        self.stories[story_id] = report
        return report

    async def record_impact(self, story_id: str,
                            impact_type: ImpactType,
                            impact_level: ImpactLevel,
                            description: str,
                            evidence_urls: list[str] = None,
                            attribution_confidence: float = 0.5) -> ImpactEvent:
        """Record a manually verified impact event."""
        event = ImpactEvent(
            event_id=str(uuid.uuid4())[:8],
            story_id=story_id,
            impact_type=impact_type,
            impact_level=impact_level,
            description=description,
            date_observed=datetime.utcnow(),
            evidence_urls=evidence_urls or [],
            verified=True,
            attribution_confidence=attribution_confidence,
        )

        if story_id in self.stories:
            self.stories[story_id].impact_events.append(event)
            self.stories[story_id].overall_impact_score = self.scorer.score(
                self.stories[story_id].impact_events
            )

        self.audit.log(
            operation="record_impact",
            category=AuditCategory.PROCESSING,
            input_summary=f"Story: {story_id}, Type: {impact_type.value}",
            output_summary=f"Impact recorded: {description[:100]}",
            duration_ms=0,
        )

        return event

    async def scan_for_impacts(self, story_id: str,
                               monitoring_text: str) -> list[ImpactEvent]:
        """Scan text for potential impact signals."""
        events = self.detector.detect_from_text(monitoring_text, story_id)

        if story_id in self.stories:
            self.stories[story_id].impact_events.extend(events)
            self.stories[story_id].overall_impact_score = self.scorer.score(
                self.stories[story_id].impact_events
            )

        return events

    async def get_report(self, story_id: str) -> StoryImpactReport | None:
        return self.stories.get(story_id)

    async def portfolio_report(self, period_start: datetime = None,
                                period_end: datetime = None) -> PortfolioImpact:
        """Generate portfolio-level impact report."""
        period_end = period_end or datetime.utcnow()
        period_start = period_start or datetime(2020, 1, 1)

        filtered = [s for s in self.stories.values()
                     if period_start <= s.published_date <= period_end]

        by_type: dict[str, int] = {}
        by_level: dict[str, int] = {}
        all_events = []

        for story in filtered:
            for event in story.impact_events:
                by_type[event.impact_type.value] = by_type.get(event.impact_type.value, 0) + 1
                by_level[event.impact_level.value] = by_level.get(event.impact_level.value, 0) + 1
                all_events.append(event)

        scores = [s.overall_impact_score for s in filtered if s.overall_impact_score > 0]
        avg_score = sum(scores) / len(scores) if scores else 0

        top_stories = sorted(filtered, key=lambda s: s.overall_impact_score, reverse=True)[:5]

        return PortfolioImpact(
            total_stories=len(filtered),
            total_impact_events=len(all_events),
            by_type=by_type,
            by_level=by_level,
            average_score=avg_score,
            top_stories=[s.story_title for s in top_stories],
            period_start=period_start,
            period_end=period_end,
        )
