"""Fact-Check Sentinel Explainability."""

from core.explainability import Explanation
from agents.fact_check_sentinel.schemas import ClaimVerification


class FactCheckExplainer:
    def explain_verification(self, result: ClaimVerification) -> Explanation:
        return Explanation(
            title=f"Fact Check: {result.claim_text[:50]}...",
            summary=f"Verdict: {result.verdict.value} (confidence: {result.confidence:.0%})",
            reasoning_steps=result.reasoning_chain,
            evidence_links=[e.source_url for e in result.evidence_items],
            confidence=result.confidence,
            uncertainty_factors=["Limited evidence"] if result.source_count < 2 else [],
        )
