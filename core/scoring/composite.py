"""
Composite Scoring

Combine multiple scores with weighted aggregation.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class WeightedScore:
    """A weighted score component."""
    name: str
    score: float
    weight: float
    contribution: float
    source_explanation: str


@dataclass
class CompositeScore:
    """
    A composite score combining multiple dimensions.
    
    Fully transparent with weight breakdown.
    """
    entity_id: str
    final_score: float
    components: list[WeightedScore]
    total_weight: float
    normalization_method: str
    computed_at: datetime = field(default_factory=datetime.utcnow)
    metadata: dict[str, Any] = field(default_factory=dict)
    
    def get_explanation(self) -> str:
        """Generate explanation of composite score."""
        lines = [
            f"Composite Score: {self.final_score:.3f}",
            f"Normalization: {self.normalization_method}",
            "",
            "Components:",
        ]
        
        for c in sorted(self.components, key=lambda x: x.contribution, reverse=True):
            lines.append(
                f"  {c.name}: {c.score:.3f} × {c.weight:.2f} = {c.contribution:.3f}"
            )
            lines.append(f"    └─ {c.source_explanation}")
        
        return "\n".join(lines)
    
    def to_dict(self) -> dict[str, Any]:
        return {
            "entity_id": self.entity_id,
            "final_score": self.final_score,
            "components": [
                {
                    "name": c.name,
                    "score": c.score,
                    "weight": c.weight,
                    "contribution": c.contribution,
                    "explanation": c.source_explanation,
                }
                for c in self.components
            ],
            "normalization_method": self.normalization_method,
            "computed_at": self.computed_at.isoformat(),
        }


class CompositeScorer:
    """
    Combine multiple scores into a single composite score.
    
    Supports:
    - Weighted average
    - Weighted sum
    - Geometric mean
    """
    
    def __init__(
        self,
        weights: dict[str, float],
        normalization: str = "weighted_average",
    ):
        """
        Initialize composite scorer.
        
        Args:
            weights: Score name to weight mapping
            normalization: "weighted_average", "weighted_sum", "geometric_mean"
        """
        self.weights = weights
        self.normalization = normalization
        
        # Normalize weights to sum to 1 for weighted average
        if normalization == "weighted_average":
            total = sum(weights.values())
            self.normalized_weights = {k: v/total for k, v in weights.items()}
        else:
            self.normalized_weights = weights
    
    def score(
        self,
        entity_id: str,
        scores: dict[str, tuple[float, str]],  # name -> (score, explanation)
    ) -> CompositeScore:
        """
        Compute composite score.
        
        Args:
            entity_id: Entity identifier
            scores: Score name to (value, explanation) mapping
            
        Returns:
            CompositeScore with full breakdown
        """
        components = []
        
        for name, (score, explanation) in scores.items():
            if name not in self.weights:
                continue
            
            weight = self.normalized_weights[name]
            contribution = score * weight
            
            components.append(WeightedScore(
                name=name,
                score=score,
                weight=weight,
                contribution=contribution,
                source_explanation=explanation,
            ))
        
        # Calculate final score based on normalization method
        if self.normalization == "weighted_average":
            final_score = sum(c.contribution for c in components)
        elif self.normalization == "weighted_sum":
            final_score = sum(c.contribution for c in components)
        elif self.normalization == "geometric_mean":
            import math
            if all(c.score > 0 for c in components):
                log_sum = sum(c.weight * math.log(c.score) for c in components)
                total_weight = sum(c.weight for c in components)
                final_score = math.exp(log_sum / total_weight) if total_weight > 0 else 0
            else:
                final_score = 0
        else:
            final_score = sum(c.contribution for c in components)
        
        return CompositeScore(
            entity_id=entity_id,
            final_score=final_score,
            components=components,
            total_weight=sum(c.weight for c in components),
            normalization_method=self.normalization,
        )
    
    def batch_score(
        self,
        entities: list[dict[str, Any]],
    ) -> list[CompositeScore]:
        """
        Score multiple entities.
        
        Args:
            entities: List of entity dicts with 'id' and score values
            
        Returns:
            List of CompositeScore objects
        """
        results = []
        
        for entity in entities:
            entity_id = entity.get("id", "unknown")
            scores = {}
            
            for name in self.weights:
                if name in entity:
                    value = entity[name]
                    explanation = entity.get(f"{name}_explanation", f"{name} score")
                    scores[name] = (value, explanation)
            
            result = self.score(entity_id, scores)
            results.append(result)
        
        return results
    
    def rank(
        self,
        entities: list[dict[str, Any]],
        top_k: int | None = None,
    ) -> list[CompositeScore]:
        """
        Rank entities by composite score.
        
        Args:
            entities: List of entity dicts
            top_k: Return only top K
            
        Returns:
            Sorted list of CompositeScore objects
        """
        scores = self.batch_score(entities)
        scores.sort(key=lambda s: s.final_score, reverse=True)
        
        if top_k:
            return scores[:top_k]
        
        return scores


class ThresholdScorer:
    """
    Score based on thresholds with clear pass/fail criteria.
    """
    
    def __init__(self, thresholds: dict[str, dict[str, float]]):
        """
        Initialize threshold scorer.
        
        Args:
            thresholds: Metric name to {min, max, target} thresholds
        """
        self.thresholds = thresholds
    
    def evaluate(
        self,
        metrics: dict[str, float],
    ) -> dict[str, dict[str, Any]]:
        """
        Evaluate metrics against thresholds.
        
        Returns:
            Evaluation results per metric
        """
        results = {}
        
        for name, value in metrics.items():
            if name not in self.thresholds:
                continue
            
            threshold = self.thresholds[name]
            min_val = threshold.get("min", float("-inf"))
            max_val = threshold.get("max", float("inf"))
            target = threshold.get("target", (min_val + max_val) / 2)
            
            passed = min_val <= value <= max_val
            
            # Distance from target (normalized)
            if max_val != min_val:
                distance_from_target = abs(value - target) / (max_val - min_val)
            else:
                distance_from_target = 0
            
            results[name] = {
                "value": value,
                "passed": passed,
                "min_threshold": min_val,
                "max_threshold": max_val,
                "target": target,
                "distance_from_target": distance_from_target,
                "explanation": (
                    f"{name}={value:.2f} is {'within' if passed else 'outside'} "
                    f"acceptable range [{min_val:.2f}, {max_val:.2f}]"
                ),
            }
        
        return results
    
    def passes_all(self, metrics: dict[str, float]) -> bool:
        """Check if all metrics pass thresholds."""
        results = self.evaluate(metrics)
        return all(r["passed"] for r in results.values())
