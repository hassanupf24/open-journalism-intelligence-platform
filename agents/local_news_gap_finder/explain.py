"""Local News Gap Finder Explainability."""

from agents.local_news_gap_finder.schemas import RegionAnalysis
from core.explainability import Explanation, ExplanationGenerator


class LocalNewsGapFinderExplainer:
    def __init__(self):
        self.generator = ExplanationGenerator("local_news_gap_finder")

    def explain_analysis(self, analysis: RegionAnalysis) -> Explanation:
        steps = [
            f"Analyzed news coverage for: {analysis.region}",
            f"Coverage score: {analysis.coverage_score:.2f}/1.00",
            f"Found {len(analysis.gaps)} coverage gaps",
            f"Population affected: {analysis.total_population:,}",
        ]

        for gap in analysis.gaps[:5]:
            steps.append(
                f"  📍 {gap.gap_type.value}: severity {gap.severity_score:.2f} - "
                f"{', '.join(gap.relevant_issues[:2])}"
            )

        story_count = sum(len(g.story_opportunities) for g in analysis.gaps)
        steps.append(f"\nGenerated {story_count} story opportunities")

        return Explanation(
            title=f"Coverage Analysis: {analysis.region}",
            summary=f"Coverage score: {analysis.coverage_score:.2f} with {len(analysis.gaps)} gaps identified",
            reasoning_steps=steps,
            evidence_links=[],
            confidence=0.6,
            uncertainty_factors=[
                "Analysis based on available public data which may be incomplete",
                "Population estimates may not reflect current demographics",
            ],
        )
