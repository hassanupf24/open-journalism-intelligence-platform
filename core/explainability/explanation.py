"""
Explanation Generator - Human-readable explanations for AI outputs.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Explanation:
    """A human-readable explanation."""
    title: str
    summary: str
    reasoning_steps: list[str]
    evidence_links: list[str]
    confidence: float
    uncertainty_factors: list[str]
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    def to_markdown(self) -> str:
        lines = [f"## {self.title}", "", self.summary, "", "### Reasoning"]
        for i, step in enumerate(self.reasoning_steps, 1):
            lines.append(f"{i}. {step}")
        if self.evidence_links:
            lines.extend(["", "### Evidence"])
            for link in self.evidence_links:
                lines.append(f"- {link}")
        if self.uncertainty_factors:
            lines.extend(["", "### ⚠️ Uncertainty Factors"])
            for factor in self.uncertainty_factors:
                lines.append(f"- {factor}")
        lines.append(f"\n*Confidence: {self.confidence:.0%}*")
        return "\n".join(lines)


class ExplanationGenerator:
    """Generate explanations for AI outputs."""
    
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
    
    def explain_score(self, entity_name: str, score: float,
                      components: list[dict], evidence: list[str]) -> Explanation:
        steps = [f"Evaluated {entity_name} across {len(components)} dimensions"]
        for comp in components:
            steps.append(f"{comp['name']}: {comp['value']:.2f} (weight: {comp['weight']:.2f})")
        
        uncertainty = []
        if score < 0.3:
            uncertainty.append("Low overall score may indicate limited data")
        if len(evidence) < 3:
            uncertainty.append("Limited supporting evidence available")
        
        return Explanation(
            title=f"Score Explanation: {entity_name}",
            summary=f"Final score of {score:.2f} based on {len(components)} factors",
            reasoning_steps=steps,
            evidence_links=evidence,
            confidence=min(1.0, len(evidence) / 5),
            uncertainty_factors=uncertainty,
        )
    
    def explain_ranking(self, query: str, results: list[dict]) -> Explanation:
        steps = [f"Searched for: '{query}'", f"Found {len(results)} relevant results"]
        for i, r in enumerate(results[:5], 1):
            steps.append(f"#{i}: {r.get('name', 'Unknown')} (score: {r.get('score', 0):.2f})")
        
        return Explanation(
            title=f"Search Results: {query}",
            summary=f"Top {min(5, len(results))} results from {len(results)} total",
            reasoning_steps=steps,
            evidence_links=[r.get('url', '') for r in results[:5] if r.get('url')],
            confidence=0.8 if results else 0.2,
            uncertainty_factors=[] if results else ["No results found"],
        )
