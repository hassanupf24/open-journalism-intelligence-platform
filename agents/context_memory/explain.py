"""Context Memory Explainability."""

from agents.context_memory.schemas import InvestigationContext, SearchResult
from core.explainability import Explanation, ExplanationGenerator


class ContextMemoryExplainer:
    def __init__(self):
        self.generator = ExplanationGenerator("context_memory")

    def explain_investigation(self, inv: InvestigationContext) -> Explanation:
        steps = [
            f"Investigation: {inv.title}",
            f"Status: {inv.status}",
            f"Total context entries: {len(inv.entries)}",
        ]

        by_type: dict[str, int] = {}
        for entry in inv.entries:
            by_type[entry.context_type.value] = by_type.get(entry.context_type.value, 0) + 1
        for ctype, count in sorted(by_type.items()):
            steps.append(f"  {ctype}: {count} entries")

        linked = sum(1 for e in inv.entries if e.related_entries)
        steps.append(f"\nAuto-linked entries: {linked}/{len(inv.entries)}")

        return Explanation(
            title=f"Investigation Context: {inv.title}",
            summary=f"{len(inv.entries)} entries, {linked} auto-linked",
            reasoning_steps=steps,
            evidence_links=[],
            confidence=0.9,
            uncertainty_factors=[
                "Auto-linking uses text similarity and may miss semantic connections",
            ],
        )

    def explain_search(self, query: str, results: list[SearchResult]) -> Explanation:
        steps = [
            f"Searched for: '{query}'",
            f"Found {len(results)} results",
        ]

        for r in results[:10]:
            steps.append(
                f"  [{r.entry.context_type.value}] {r.entry.title} "
                f"(relevance: {r.relevance_score:.2f})"
            )

        return Explanation(
            title=f"Context Search: {query}",
            summary=f"Found {len(results)} matching entries",
            reasoning_steps=steps,
            evidence_links=[],
            confidence=0.8 if results else 0.3,
            uncertainty_factors=["Search uses keyword matching and may not capture semantic relevance"],
        )
