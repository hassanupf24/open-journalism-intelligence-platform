"""Interview Intelligence Explainability."""

from agents.interview_intelligence.schemas import InterviewBrief
from core.explainability import Explanation, ExplanationGenerator


class InterviewIntelligenceExplainer:
    def __init__(self):
        self.generator = ExplanationGenerator("interview_intelligence")

    def explain_brief(self, brief: InterviewBrief) -> Explanation:
        steps = [
            f"Prepared interview brief for: {brief.subject_name}",
            f"Analyzed {len(brief.sources_used)} background documents",
            f"Generated {len(brief.questions)} interview questions",
            f"Key topics: {', '.join(brief.key_topics)}",
            f"Reconstructed {len(brief.timeline)} timeline events",
            f"Detected {len(brief.potential_contradictions)} potential contradictions",
        ]

        for i, q in enumerate(brief.questions[:5], 1):
            steps.append(f"  Q{i} [{q.question_type.value}]: {q.question[:80]}...")

        for contra in brief.potential_contradictions[:3]:
            steps.append(f"  ⚠️ Contradiction: {contra.description}")

        uncertainty = []
        if not brief.sources_used:
            uncertainty.append("No background documents provided - questions are generic")
        if not brief.potential_contradictions:
            uncertainty.append("No contradictions detected - may need manual review")

        return Explanation(
            title=f"Interview Brief: {brief.subject_name}",
            summary=f"{len(brief.questions)} questions across {len(brief.key_topics)} topics",
            reasoning_steps=steps,
            evidence_links=[],
            confidence=0.7 if brief.sources_used else 0.4,
            uncertainty_factors=uncertainty,
        )
