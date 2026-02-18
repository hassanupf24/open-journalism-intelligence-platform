"""Ethics & Bias Auditor Explainability."""

from agents.ethics_bias_auditor.schemas import AuditResult
from core.explainability import Explanation, ExplanationGenerator


class EthicsBiasAuditorExplainer:
    """Generate explanations for Ethics & Bias Auditor outputs."""

    def __init__(self):
        self.generator = ExplanationGenerator("ethics_bias_auditor")

    def explain_audit(self, result: AuditResult) -> Explanation:
        steps = [
            f"Audited {result.audited_word_count} words of content",
            f"Overall score: {result.overall_score:.2f}/1.00",
            f"Source diversity: {result.source_diversity_score:.2f}",
            f"Perspective balance: {result.perspective_balance_score:.2f}",
            f"Language neutrality: {result.language_neutrality_score:.2f}",
            f"Found {len(result.issues)} potential issues",
        ]

        for issue in result.issues[:5]:
            steps.append(f"  ⚠️ [{issue.severity.value}] {issue.description}")

        if result.stakeholders:
            steps.append(f"\nStakeholder analysis ({len(result.stakeholders)} identified):")
            for s in result.stakeholders[:5]:
                steps.append(f"  {s.stakeholder}: {s.mention_count} mentions ({s.sentiment})")

        uncertainty = [
            "Bias detection is keyword-based and may not capture subtle or contextual bias",
            "Source diversity analysis may not reflect the quality of sources",
        ]

        return Explanation(
            title="Ethics & Bias Audit",
            summary=f"Score: {result.overall_score:.2f}/1.00 with {len(result.issues)} issue(s)",
            reasoning_steps=steps,
            evidence_links=[],
            confidence=0.7,
            uncertainty_factors=uncertainty,
        )
