"""Money Trail Pipeline - Financial connection tracing and network analysis."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
import uuid

from loguru import logger

from core.explainability import AuditTrail, AuditCategory
from agents.money_trail.schemas import (
    Entity, Relationship, OwnershipChain, EntityType, RelationshipType,
)


@dataclass
class NetworkNode:
    """A node in the ownership network."""
    entity_id: str
    name: str
    entity_type: EntityType
    connections: int = 0
    centrality_score: float = 0.0


@dataclass
class NetworkAnalysis:
    """Results of network analysis."""
    nodes: list[NetworkNode]
    total_relationships: int
    max_depth: int
    key_entities: list[str]
    isolated_entities: list[str]
    circular_ownership: list[list[str]]


class CorporateRegistryClient:
    """Client for querying open corporate registries."""

    async def search_company(self, name: str, jurisdiction: str = None) -> list[dict]:
        """Search for companies in open registries."""
        # Would query OpenCorporates API, SEC EDGAR, etc.
        return [{
            "name": name,
            "jurisdiction": jurisdiction or "unknown",
            "status": "active",
            "registration_number": f"REG-{uuid.uuid4().hex[:8].upper()}",
            "source": "opencorporates",
        }]

    async def get_officers(self, company_id: str) -> list[dict]:
        """Get officers/directors of a company."""
        return []

    async def get_filings(self, company_id: str) -> list[dict]:
        """Get regulatory filings for a company."""
        return []


class OwnershipAnalyzer:
    """Analyze ownership structures and find beneficial owners."""

    def __init__(self):
        self._visited: set[str] = set()

    def trace_ownership(self, entity_id: str,
                        entities: dict[str, Entity],
                        relationships: list[Relationship],
                        max_depth: int = 5) -> OwnershipChain:
        """Trace ownership chain from an entity up to ultimate beneficial owners."""
        self._visited.clear()
        chain_entities = []
        chain_relationships = []
        ubos = []

        self._trace_recursive(
            entity_id, entities, relationships,
            chain_entities, chain_relationships, ubos,
            depth=0, max_depth=max_depth,
        )

        return OwnershipChain(
            root_entity=entity_id,
            entities=chain_entities,
            relationships=chain_relationships,
            ultimate_beneficial_owners=ubos,
            chain_depth=max_depth,
            confidence=self._calculate_confidence(chain_relationships),
        )

    def _trace_recursive(self, entity_id, entities, relationships,
                         chain_entities, chain_rels, ubos,
                         depth, max_depth):
        if depth > max_depth or entity_id in self._visited:
            return
        self._visited.add(entity_id)

        entity = entities.get(entity_id)
        if entity:
            chain_entities.append(entity)

        # Find owner relationships
        owners = [r for r in relationships if r.target_entity == entity_id]

        if not owners and entity:
            if entity.entity_type == EntityType.PERSON:
                ubos.append(entity_id)
            return

        for rel in owners:
            chain_rels.append(rel)
            self._trace_recursive(
                rel.source_entity, entities, relationships,
                chain_entities, chain_rels, ubos,
                depth + 1, max_depth,
            )

    def _calculate_confidence(self, relationships: list[Relationship]) -> float:
        if not relationships:
            return 0.3
        evidence_count = sum(1 for r in relationships if r.evidence_urls)
        return min(1.0, 0.3 + (evidence_count / len(relationships)) * 0.7)

    def detect_circular_ownership(self, entities: dict[str, Entity],
                                   relationships: list[Relationship]) -> list[list[str]]:
        """Detect circular ownership structures."""
        cycles = []
        visited = set()

        for entity_id in entities:
            if entity_id in visited:
                continue
            path = []
            self._find_cycle(entity_id, relationships, visited, path, cycles)

        return cycles

    def _find_cycle(self, entity_id, relationships, visited, path, cycles):
        if entity_id in path:
            cycle_start = path.index(entity_id)
            cycles.append(path[cycle_start:] + [entity_id])
            return
        if entity_id in visited:
            return

        path.append(entity_id)
        for rel in relationships:
            if rel.source_entity == entity_id:
                self._find_cycle(rel.target_entity, relationships, visited, path, cycles)
        path.pop()
        visited.add(entity_id)


class NetworkGraphBuilder:
    """Build and analyze relationship graphs."""

    def build_graph(self, entities: dict[str, Entity],
                    relationships: list[Relationship]) -> NetworkAnalysis:
        """Build network analysis from entities and relationships."""
        # Calculate connections per entity
        connection_count: dict[str, int] = {}
        for rel in relationships:
            connection_count[rel.source_entity] = connection_count.get(rel.source_entity, 0) + 1
            connection_count[rel.target_entity] = connection_count.get(rel.target_entity, 0) + 1

        nodes = []
        for eid, entity in entities.items():
            conns = connection_count.get(eid, 0)
            nodes.append(NetworkNode(
                entity_id=eid,
                name=entity.name,
                entity_type=entity.entity_type,
                connections=conns,
                centrality_score=conns / max(len(entities), 1),
            ))

        # Identify key entities (high centrality)
        nodes.sort(key=lambda n: n.centrality_score, reverse=True)
        key_entities = [n.entity_id for n in nodes[:5] if n.connections > 0]
        isolated = [n.entity_id for n in nodes if n.connections == 0]

        return NetworkAnalysis(
            nodes=nodes,
            total_relationships=len(relationships),
            max_depth=0,
            key_entities=key_entities,
            isolated_entities=isolated,
            circular_ownership=[],
        )

    def to_mermaid(self, entities: dict[str, Entity],
                   relationships: list[Relationship]) -> str:
        """Generate Mermaid diagram for the network."""
        lines = ["graph TD"]
        for rel in relationships:
            source_name = entities.get(rel.source_entity, Entity(
                entity_id=rel.source_entity, name=rel.source_entity,
                entity_type=EntityType.COMPANY,
            )).name
            target_name = entities.get(rel.target_entity, Entity(
                entity_id=rel.target_entity, name=rel.target_entity,
                entity_type=EntityType.COMPANY,
            )).name
            pct = f" ({rel.ownership_percentage}%)" if rel.ownership_percentage else ""
            lines.append(f"    {rel.source_entity}[{source_name}] -->|{rel.relationship_type.value}{pct}| {rel.target_entity}[{target_name}]")
        return "\n".join(lines)


class MoneyTrailPipeline:
    """Full money trail investigation pipeline."""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.registry = CorporateRegistryClient()
        self.ownership_analyzer = OwnershipAnalyzer()
        self.graph_builder = NetworkGraphBuilder()
        self.audit = AuditTrail("money_trail")

    async def investigate(self, entity_name: str,
                          jurisdiction: str = None,
                          max_depth: int = 3) -> dict:
        """Run full investigation on an entity."""
        start_time = datetime.utcnow()

        # Step 1: Search for entity
        results = await self.registry.search_company(entity_name, jurisdiction)

        entities: dict[str, Entity] = {}
        relationships: list[Relationship] = []

        for result in results:
            entity = Entity(
                entity_id=str(uuid.uuid4())[:8],
                name=result["name"],
                entity_type=EntityType.COMPANY,
                jurisdiction=result.get("jurisdiction"),
                registration_number=result.get("registration_number"),
                status=result.get("status", "active"),
                source_urls=[f"opencorporates.com/companies/{result.get('registration_number', '')}"],
            )
            entities[entity.entity_id] = entity

        # Step 2: Build ownership chain
        root_id = list(entities.keys())[0] if entities else ""
        chain = self.ownership_analyzer.trace_ownership(
            root_id, entities, relationships, max_depth,
        )

        # Step 3: Network analysis
        network = self.graph_builder.build_graph(entities, relationships)

        # Step 4: Detect circular ownership
        cycles = self.ownership_analyzer.detect_circular_ownership(entities, relationships)

        duration = (datetime.utcnow() - start_time).total_seconds() * 1000

        self.audit.log(
            operation="investigate",
            category=AuditCategory.PROCESSING,
            input_summary=f"Entity: {entity_name}",
            output_summary=f"Found {len(entities)} entities, {len(relationships)} relationships",
            duration_ms=duration,
        )

        return {
            "entity_name": entity_name,
            "entities": entities,
            "relationships": relationships,
            "ownership_chain": chain,
            "network_analysis": network,
            "circular_ownership": cycles,
            "mermaid_diagram": self.graph_builder.to_mermaid(entities, relationships),
        }
