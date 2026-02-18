"""Legal Radar Explainability."""

from agents.legal_radar.schemas import LegalMonitorReport
from core.explainability import Explanation, ExplanationGenerator


class LegalRadarExplainer:
    def __init__(self):
        self.generator = ExplanationGenerator("legal_radar")

    def explain_report(self, report: LegalMonitorReport) -> Explanation:
        steps = [
            f"Monitoring {len(report.watched_entities)} entities and {len(report.watched_cases)} cases",
            f"Active cases: {len(report.active_cases)}",
            f"Recent updates: {len(report.recent_updates)}",
        ]

        for case in report.active_cases[:5]:
            steps.append(f"  📋 {case.title} [{case.case_type.value}] - {case.status.value}")

        if report.trends:
            steps.append(f"\nDetected {len(report.trends)} trends:")
            for trend in report.trends[:5]:
                steps.append(f"  📈 {trend.description} (significance: {trend.significance:.2f})")

        return Explanation(
            title="Legal Monitoring Report",
            summary=f"{len(report.active_cases)} active cases, {len(report.trends)} trends",
            reasoning_steps=steps,
            evidence_links=[c.source_url for c in report.active_cases if c.source_url][:10],
            confidence=0.7,
            uncertainty_factors=["Court records may not be updated in real-time"],
        )
