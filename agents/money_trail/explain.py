"""Money Trail Explainability - Explanations for financial investigations."""

from agents.money_trail.schemas import Entity, OwnershipChain
from core.explainability import Explanation, ExplanationGenerator


class MoneyTrailExplainer:
    """Generate explanations for Money Trail outputs."""

    def __init__(self):
        self.generator = ExplanationGenerator("money_trail")

    def explain_ownership_chain(self, chain: OwnershipChain,
                                 entities: dict[str, Entity]) -> Explanation:
        """Explain an ownership chain investigation."""
        root = entities.get(chain.root_entity)
        root_name = root.name if root else chain.root_entity

        steps = [
            f"Investigated ownership structure of: {root_name}",
            f"Traced {len(chain.entities)} entities in the ownership chain",
            f"Found {len(chain.relationships)} ownership relationships",
            f"Maximum chain depth: {chain.chain_depth}",
        ]

        if chain.ultimate_beneficial_owners:
            steps.append(f"Identified {len(chain.ultimate_beneficial_owners)} ultimate beneficial owner(s)")
            for ubo_id in chain.ultimate_beneficial_owners:
                ubo = entities.get(ubo_id)
                steps.append(f"  → {ubo.name if ubo else ubo_id}")
        else:
            steps.append("No ultimate beneficial owners identified at this depth")

        for rel in chain.relationships[:5]:
            source = entities.get(rel.source_entity)
            target = entities.get(rel.target_entity)
            pct = f" ({rel.ownership_percentage}%)" if rel.ownership_percentage else ""
            steps.append(
                f"  {source.name if source else rel.source_entity} "
                f"→ {rel.relationship_type.value}{pct} → "
                f"{target.name if target else rel.target_entity}"
            )

        uncertainty = []
        if chain.confidence < 0.5:
            uncertainty.append("Low confidence - limited evidence available")
        if not chain.ultimate_beneficial_owners:
            uncertainty.append("Ownership chain may continue beyond analyzed depth")
        uncertainty.append("Corporate registries may not reflect real-time changes")

        return Explanation(
            title=f"Ownership Investigation: {root_name}",
            summary=f"Traced {len(chain.entities)} entities with {chain.confidence:.0%} confidence",
            reasoning_steps=steps,
            evidence_links=[url for e in chain.entities for url in e.source_urls],
            confidence=chain.confidence,
            uncertainty_factors=uncertainty,
        )

    def explain_network(self, analysis_result: dict) -> Explanation:
        """Explain network analysis results."""
        network = analysis_result.get("network_analysis")
        entity_name = analysis_result.get("entity_name", "Unknown")

        steps = [
            f"Analyzed financial network around: {entity_name}",
            f"Network contains {len(network.nodes)} entities",
            f"Total relationships: {network.total_relationships}",
        ]

        if network.key_entities:
            steps.append(f"Key entities (high centrality): {len(network.key_entities)}")
        if network.isolated_entities:
            steps.append(f"Isolated entities: {len(network.isolated_entities)}")
        if analysis_result.get("circular_ownership"):
            steps.append(f"⚠️ Circular ownership detected: {len(analysis_result['circular_ownership'])} cycles")

        return Explanation(
            title=f"Financial Network: {entity_name}",
            summary=f"Network of {len(network.nodes)} entities with {network.total_relationships} relationships",
            reasoning_steps=steps,
            evidence_links=[],
            confidence=0.6,
            uncertainty_factors=["Network analysis based on available public records only"],
        )
