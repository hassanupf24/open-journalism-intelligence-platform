"""Impact Tracker Explainability."""

from agents.impact_tracker.schemas import StoryImpactReport, PortfolioImpact
from core.explainability import Explanation, ExplanationGenerator


class ImpactTrackerExplainer:
    def __init__(self):
        self.generator = ExplanationGenerator("impact_tracker")

    def explain_story_impact(self, report: StoryImpactReport) -> Explanation:
        steps = [
            f"Story: {report.story_title}",
            f"Published: {report.published_date.strftime('%Y-%m-%d')}",
            f"Overall impact score: {report.overall_impact_score:.2f}",
            f"Impact events: {len(report.impact_events)}",
        ]

        for event in report.impact_events:
            verified_tag = " ✓" if event.verified else " ?"
            steps.append(
                f"  [{event.impact_level.value}] {event.impact_type.value}: "
                f"{event.description[:80]}{verified_tag}"
            )

        uncertainty = []
        unverified = [e for e in report.impact_events if not e.verified]
        if unverified:
            uncertainty.append(f"{len(unverified)} impact events are unverified")

        return Explanation(
            title=f"Impact Report: {report.story_title}",
            summary=f"Score: {report.overall_impact_score:.2f} with {len(report.impact_events)} events",
            reasoning_steps=steps,
            evidence_links=[url for e in report.impact_events for url in e.evidence_urls][:10],
            confidence=report.overall_impact_score,
            uncertainty_factors=uncertainty,
        )

    def explain_portfolio(self, portfolio: PortfolioImpact) -> Explanation:
        steps = [
            f"Portfolio of {portfolio.total_stories} stories",
            f"Total impact events: {portfolio.total_impact_events}",
            f"Average impact score: {portfolio.average_score:.2f}",
        ]

        if portfolio.by_type:
            steps.append("\nImpact by type:")
            for t, count in sorted(portfolio.by_type.items(), key=lambda x: -x[1]):
                steps.append(f"  {t}: {count}")

        if portfolio.top_stories:
            steps.append("\nTop stories:")
            for title in portfolio.top_stories:
                steps.append(f"  🏆 {title}")

        return Explanation(
            title="Portfolio Impact Report",
            summary=f"{portfolio.total_stories} stories, {portfolio.total_impact_events} total impacts",
            reasoning_steps=steps,
            evidence_links=[],
            confidence=0.7,
            uncertainty_factors=["Impact attribution involves editorial judgment"],
        )
