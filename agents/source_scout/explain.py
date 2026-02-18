"""Source Scout Explainability - Generate explanations for outputs."""

from agents.source_scout.schemas import Source, SourceSearchResult
from core.explainability import Explanation, ExplanationGenerator


class SourceScoutExplainer:
    """Generate explanations for Source Scout outputs."""
    
    def __init__(self):
        self.generator = ExplanationGenerator("source_scout")
    
    def explain_source(self, source: Source) -> Explanation:
        """Generate explanation for a source recommendation."""
        steps = [
            f"Identified {source.name} as potential expert source",
            f"Verified {source.publication_count} publications in relevant fields",
            f"Found {source.citation_count} citations indicating impact",
            f"Current affiliation: {source.current_affiliation or 'Unknown'}",
        ]
        
        for fc in source.credibility.feature_contributions:
            steps.append(f"{fc['feature']}: contributed {fc['contribution']:+.3f} to score")
        
        uncertainty = source.credibility.uncertainty_reasons.copy()
        if source.credibility.confidence < 0.5:
            uncertainty.append("Low confidence due to limited data")
        
        return Explanation(
            title=f"Source Assessment: {source.name}",
            summary=f"Credibility score of {source.credibility.overall_score:.2f} based on {len(source.credibility.feature_contributions)} factors",
            reasoning_steps=steps,
            evidence_links=source.evidence_urls,
            confidence=source.credibility.confidence,
            uncertainty_factors=uncertainty,
        )
    
    def explain_ranking(self, result: SourceSearchResult) -> Explanation:
        """Explain the ranking of sources."""
        steps = [
            f"Searched for experts on: {result.request.topic}",
            f"Queried {len(result.data_sources_used)} data sources: {', '.join(result.data_sources_used)}",
            f"Found {result.total_candidates} potential candidates",
            f"Applied credibility scoring to all candidates",
            f"Ranked by combined score (60% credibility, 40% relevance)",
            f"Returned top {len(result.sources)} sources",
        ]
        
        for i, source in enumerate(result.sources[:5], 1):
            steps.append(f"#{i}: {source.name} (score: {source.combined_score:.2f})")
        
        uncertainty = []
        if result.total_candidates < 10:
            uncertainty.append("Limited candidate pool may affect diversity")
        
        return Explanation(
            title=f"Source Search: {result.request.topic}",
            summary=f"Found {len(result.sources)} credible sources from {result.total_candidates} candidates",
            reasoning_steps=steps,
            evidence_links=[],
            confidence=0.8 if result.sources else 0.2,
            uncertainty_factors=uncertainty,
        )
