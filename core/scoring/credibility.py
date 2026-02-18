"""
Credibility Scoring

Decomposable credibility scoring for sources and claims.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class CredibilityDimension(Enum):
    """Dimensions of credibility."""
    EXPERTISE = "expertise"
    TRACK_RECORD = "track_record"
    INSTITUTIONAL_AFFILIATION = "institutional_affiliation"
    CITATION_IMPACT = "citation_impact"
    CONSISTENCY = "consistency"
    TRANSPARENCY = "transparency"
    RECENCY = "recency"


@dataclass
class FeatureContribution:
    """A feature's contribution to the final score."""
    feature_name: str
    dimension: CredibilityDimension
    raw_value: float
    weight: float
    contribution: float  # raw_value * weight
    explanation: str
    evidence_links: list[str] = field(default_factory=list)
    
    def to_dict(self) -> dict[str, Any]:
        return {
            "feature": self.feature_name,
            "dimension": self.dimension.value,
            "raw_value": self.raw_value,
            "weight": self.weight,
            "contribution": self.contribution,
            "explanation": self.explanation,
            "evidence": self.evidence_links,
        }


@dataclass
class CredibilityScore:
    """
    A fully decomposable credibility score.
    
    Every score comes with:
    - Feature-level breakdown
    - Evidence links
    - Uncertainty indicators
    """
    entity_id: str
    entity_name: str
    final_score: float  # 0.0 to 1.0
    confidence: float  # How confident we are in this score
    feature_contributions: list[FeatureContribution]
    dimension_scores: dict[CredibilityDimension, float]
    evidence_count: int
    uncertainty_reasons: list[str]
    computed_at: datetime = field(default_factory=datetime.utcnow)
    metadata: dict[str, Any] = field(default_factory=dict)
    
    def get_explanation(self) -> str:
        """Generate human-readable explanation."""
        lines = [
            f"Credibility Score for {self.entity_name}: {self.final_score:.2f}",
            f"Confidence: {self.confidence:.2f}",
            "",
            "Score Breakdown:",
        ]
        
        # Group by dimension
        by_dimension: dict[CredibilityDimension, list[FeatureContribution]] = {}
        for fc in self.feature_contributions:
            by_dimension.setdefault(fc.dimension, []).append(fc)
        
        for dim, contributions in by_dimension.items():
            dim_score = self.dimension_scores.get(dim, 0)
            lines.append(f"\n  {dim.value.replace('_', ' ').title()}: {dim_score:.2f}")
            
            for fc in contributions:
                lines.append(f"    - {fc.feature_name}: {fc.contribution:+.3f}")
                lines.append(f"      {fc.explanation}")
        
        if self.uncertainty_reasons:
            lines.append("\nUncertainty Factors:")
            for reason in self.uncertainty_reasons:
                lines.append(f"  ⚠ {reason}")
        
        return "\n".join(lines)
    
    def to_dict(self) -> dict[str, Any]:
        return {
            "entity_id": self.entity_id,
            "entity_name": self.entity_name,
            "final_score": self.final_score,
            "confidence": self.confidence,
            "features": [fc.to_dict() for fc in self.feature_contributions],
            "dimensions": {d.value: s for d, s in self.dimension_scores.items()},
            "evidence_count": self.evidence_count,
            "uncertainty_reasons": self.uncertainty_reasons,
            "computed_at": self.computed_at.isoformat(),
        }


class CredibilityScorer:
    """
    Score credibility using transparent, linear scoring.
    
    All scores are fully decomposable with feature contributions.
    No black-box models.
    """
    
    # Default feature weights (additive scoring)
    DEFAULT_WEIGHTS = {
        # Expertise dimension
        "publication_count": 0.15,
        "h_index": 0.20,
        "domain_expertise": 0.15,
        
        # Track record dimension
        "correction_rate": -0.10,
        "retraction_count": -0.20,
        "citation_growth": 0.10,
        
        # Institutional affiliation dimension
        "institution_rank": 0.10,
        "affiliation_stability": 0.05,
        
        # Citation impact dimension
        "total_citations": 0.10,
        "citation_diversity": 0.05,
        
        # Recency dimension
        "recent_activity": 0.05,
        "last_publication_age": -0.05,
    }
    
    def __init__(
        self,
        weights: dict[str, float] | None = None,
        min_evidence_threshold: int = 3,
    ):
        """
        Initialize credibility scorer.
        
        Args:
            weights: Custom feature weights (optional)
            min_evidence_threshold: Min evidence for high confidence
        """
        self.weights = weights or self.DEFAULT_WEIGHTS.copy()
        self.min_evidence_threshold = min_evidence_threshold
        
        # Map features to dimensions
        self.feature_dimensions = {
            "publication_count": CredibilityDimension.EXPERTISE,
            "h_index": CredibilityDimension.EXPERTISE,
            "domain_expertise": CredibilityDimension.EXPERTISE,
            "correction_rate": CredibilityDimension.TRACK_RECORD,
            "retraction_count": CredibilityDimension.TRACK_RECORD,
            "citation_growth": CredibilityDimension.TRACK_RECORD,
            "institution_rank": CredibilityDimension.INSTITUTIONAL_AFFILIATION,
            "affiliation_stability": CredibilityDimension.INSTITUTIONAL_AFFILIATION,
            "total_citations": CredibilityDimension.CITATION_IMPACT,
            "citation_diversity": CredibilityDimension.CITATION_IMPACT,
            "recent_activity": CredibilityDimension.RECENCY,
            "last_publication_age": CredibilityDimension.RECENCY,
        }
    
    def _normalize_value(
        self,
        value: float,
        feature: str,
        context: dict[str, Any] | None = None,
    ) -> float:
        """
        Normalize feature value to 0-1 range.
        
        Uses context-aware normalization when available.
        """
        # Default normalization parameters
        normalization = {
            "publication_count": {"min": 0, "max": 100},
            "h_index": {"min": 0, "max": 50},
            "domain_expertise": {"min": 0, "max": 1},  # Already normalized
            "correction_rate": {"min": 0, "max": 0.1},
            "retraction_count": {"min": 0, "max": 3},
            "citation_growth": {"min": -0.5, "max": 0.5},
            "institution_rank": {"min": 0, "max": 1},
            "affiliation_stability": {"min": 0, "max": 1},
            "total_citations": {"min": 0, "max": 5000},
            "citation_diversity": {"min": 0, "max": 1},
            "recent_activity": {"min": 0, "max": 1},
            "last_publication_age": {"min": 0, "max": 10},  # years
        }
        
        if feature not in normalization:
            return max(0, min(1, value))  # Clamp to 0-1
        
        params = normalization[feature]
        min_val = params["min"]
        max_val = params["max"]
        
        if max_val == min_val:
            return 0.5
        
        normalized = (value - min_val) / (max_val - min_val)
        return max(0, min(1, normalized))
    
    def _generate_explanation(
        self,
        feature: str,
        raw_value: float,
        normalized_value: float,
    ) -> str:
        """Generate explanation for feature contribution."""
        explanations = {
            "publication_count": f"Published {int(raw_value)} works in relevant fields",
            "h_index": f"H-index of {int(raw_value)} indicates citation impact",
            "domain_expertise": f"Domain expertise score: {raw_value:.2f}",
            "correction_rate": f"Correction rate: {raw_value*100:.1f}% of publications",
            "retraction_count": f"{int(raw_value)} retractions on record",
            "citation_growth": f"Citation trend: {raw_value*100:+.1f}% annual change",
            "institution_rank": f"Institutional ranking score: {raw_value:.2f}",
            "affiliation_stability": f"Affiliation stability: {raw_value:.2f}",
            "total_citations": f"Total citations: {int(raw_value)}",
            "citation_diversity": f"Citation diversity: {raw_value:.2f}",
            "recent_activity": f"Recent activity score: {raw_value:.2f}",
            "last_publication_age": f"Last publication: {raw_value:.1f} years ago",
        }
        
        return explanations.get(feature, f"{feature}: {raw_value}")
    
    def score(
        self,
        entity_id: str,
        entity_name: str,
        features: dict[str, float],
        evidence_links: dict[str, list[str]] | None = None,
    ) -> CredibilityScore:
        """
        Compute credibility score.
        
        Args:
            entity_id: Unique identifier for entity
            entity_name: Display name
            features: Feature name to value mapping
            evidence_links: Optional evidence URLs per feature
            
        Returns:
            Fully decomposed CredibilityScore
        """
        evidence_links = evidence_links or {}
        contributions = []
        dimension_totals: dict[CredibilityDimension, float] = {}
        dimension_counts: dict[CredibilityDimension, int] = {}
        uncertainty_reasons = []
        
        # Calculate contributions
        for feature, raw_value in features.items():
            if feature not in self.weights:
                continue
            
            weight = self.weights[feature]
            normalized = self._normalize_value(raw_value, feature)
            contribution = normalized * weight
            
            dimension = self.feature_dimensions.get(
                feature, CredibilityDimension.EXPERTISE
            )
            
            dimension_totals[dimension] = dimension_totals.get(dimension, 0) + contribution
            dimension_counts[dimension] = dimension_counts.get(dimension, 0) + 1
            
            fc = FeatureContribution(
                feature_name=feature,
                dimension=dimension,
                raw_value=raw_value,
                weight=weight,
                contribution=contribution,
                explanation=self._generate_explanation(feature, raw_value, normalized),
                evidence_links=evidence_links.get(feature, []),
            )
            contributions.append(fc)
        
        # Calculate dimension scores (average of contributions)
        dimension_scores = {}
        for dim, total in dimension_totals.items():
            count = dimension_counts[dim]
            dimension_scores[dim] = total / count if count > 0 else 0
        
        # Calculate final score (sum of contributions, normalized)
        total_contribution = sum(fc.contribution for fc in contributions)
        max_possible = sum(abs(w) for w in self.weights.values())
        
        # Normalize to 0-1 range
        final_score = (total_contribution + max_possible/2) / max_possible
        final_score = max(0, min(1, final_score))
        
        # Calculate confidence
        evidence_count = sum(len(links) for links in evidence_links.values())
        feature_coverage = len(features) / len(self.weights)
        
        if evidence_count < self.min_evidence_threshold:
            uncertainty_reasons.append(
                f"Limited evidence ({evidence_count} sources, minimum {self.min_evidence_threshold})"
            )
        
        if feature_coverage < 0.5:
            uncertainty_reasons.append(
                f"Incomplete data ({feature_coverage*100:.0f}% of features available)"
            )
        
        confidence = min(
            1.0,
            (evidence_count / self.min_evidence_threshold) * 0.5 +
            feature_coverage * 0.5
        )
        
        return CredibilityScore(
            entity_id=entity_id,
            entity_name=entity_name,
            final_score=final_score,
            confidence=confidence,
            feature_contributions=contributions,
            dimension_scores=dimension_scores,
            evidence_count=evidence_count,
            uncertainty_reasons=uncertainty_reasons,
        )
    
    def compare(
        self,
        score1: CredibilityScore,
        score2: CredibilityScore,
    ) -> dict[str, Any]:
        """
        Compare two credibility scores.
        
        Args:
            score1: First score
            score2: Second score
            
        Returns:
            Comparison analysis
        """
        comparison = {
            "entities": [score1.entity_name, score2.entity_name],
            "final_scores": [score1.final_score, score2.final_score],
            "difference": score1.final_score - score2.final_score,
            "dimension_comparison": {},
            "key_differences": [],
        }
        
        # Compare dimensions
        all_dims = set(score1.dimension_scores.keys()) | set(score2.dimension_scores.keys())
        
        for dim in all_dims:
            s1 = score1.dimension_scores.get(dim, 0)
            s2 = score2.dimension_scores.get(dim, 0)
            diff = s1 - s2
            
            comparison["dimension_comparison"][dim.value] = {
                score1.entity_name: s1,
                score2.entity_name: s2,
                "difference": diff,
            }
            
            if abs(diff) > 0.1:
                winner = score1.entity_name if diff > 0 else score2.entity_name
                comparison["key_differences"].append(
                    f"{winner} scores higher on {dim.value} ({abs(diff):.2f} difference)"
                )
        
        return comparison
