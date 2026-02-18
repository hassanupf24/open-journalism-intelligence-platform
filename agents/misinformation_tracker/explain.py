"""Misinformation Tracker Explainability - Explanations for narrative tracking."""

from agents.misinformation_tracker.schemas import Narrative, SpreadPattern, ClaimCluster
from core.explainability import Explanation, ExplanationGenerator


class MisinformationTrackerExplainer:
    """Generate explanations for Misinformation Tracker outputs."""

    def __init__(self):
        self.generator = ExplanationGenerator("misinformation_tracker")

    def explain_narrative(self, narrative: Narrative,
                          mutations: list = None) -> Explanation:
        """Explain a tracked narrative."""
        steps = [
            f"Tracking narrative: '{narrative.core_claim[:100]}'",
            f"First observed: {narrative.first_seen.isoformat()}",
            f"Total variants: {len(narrative.variants)}",
            f"Cluster size: {narrative.cluster_size}",
            f"Origin hypothesis: {narrative.origin_hypothesis}",
        ]

        if mutations:
            steps.append(f"\nDetected {len(mutations)} mutations:")
            for m in mutations[:5]:
                steps.append(f"  - {m.mutation_type}: similarity {m.similarity_score:.2f}")

        if len(narrative.variants) > 1:
            steps.append("\nVariant examples:")
            for v in narrative.variants[:3]:
                steps.append(f'  "{v[:80]}..."')

        uncertainty = [
            "Claim fingerprinting uses text normalization which may miss semantic equivalence",
        ]
        if narrative.confidence < 0.5:
            uncertainty.append("Low confidence in origin attribution")

        return Explanation(
            title=f"Narrative Tracking: {narrative.narrative_id}",
            summary=f"Tracked {narrative.cluster_size} instances with {len(narrative.variants)} variants",
            reasoning_steps=steps,
            evidence_links=[],
            confidence=narrative.confidence,
            uncertainty_factors=uncertainty,
        )

    def explain_spread(self, spread: SpreadPattern) -> Explanation:
        """Explain a narrative's spread pattern."""
        steps = [
            f"Analyzed spread of narrative: {spread.narrative_id}",
            f"Total instances: {spread.total_instances}",
            f"Earliest observation: {spread.earliest_date.isoformat()}",
            f"Velocity score: {spread.velocity_score:.2f}",
        ]

        if spread.geographic_distribution:
            steps.append("Geographic distribution:")
            for region, count in sorted(
                spread.geographic_distribution.items(), key=lambda x: -x[1]
            ):
                steps.append(f"  {region}: {count} instances")

        if spread.sources:
            steps.append(f"Observed across {len(spread.sources)} sources")

        uncertainty = ["Spread analysis limited to observed instances"]
        if spread.velocity_score > 0.7:
            uncertainty.append("High velocity may indicate coordinated amplification")

        return Explanation(
            title=f"Spread Analysis: {spread.narrative_id}",
            summary=f"{spread.total_instances} instances, velocity: {spread.velocity_score:.2f}",
            reasoning_steps=steps,
            evidence_links=[s.get("url", "") for s in spread.sources[:10] if s.get("url")],
            confidence=0.6,
            uncertainty_factors=uncertainty,
        )

    def explain_clusters(self, clusters: list[ClaimCluster]) -> Explanation:
        """Explain claim clustering results."""
        steps = [
            f"Clustered claims into {len(clusters)} groups",
        ]

        for i, cluster in enumerate(clusters[:10], 1):
            steps.append(
                f"  Cluster {i}: {len(cluster.member_claims)} claims - "
                f'"{cluster.representative_claim[:60]}..."'
            )

        return Explanation(
            title="Claim Clustering Analysis",
            summary=f"Identified {len(clusters)} distinct narrative clusters",
            reasoning_steps=steps,
            evidence_links=[],
            confidence=0.7,
            uncertainty_factors=["Clustering uses text similarity which may not capture semantic meaning"],
        )
