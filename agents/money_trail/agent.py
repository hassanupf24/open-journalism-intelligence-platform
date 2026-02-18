"""Money Trail Agent."""

import uuid
from agents.money_trail.schemas import Entity, Relationship, OwnershipChain, EntityType, RelationshipType


class MoneyTrailAgent:
    """Follow financial connections using open corporate registries."""
    
    def __init__(self):
        self.entities: dict[str, Entity] = {}
        self.relationships: list[Relationship] = []
    
    async def lookup_entity(self, name: str, jurisdiction: str = None) -> Entity | None:
        # Placeholder - would query OpenCorporates, SEC EDGAR
        entity = Entity(
            entity_id=str(uuid.uuid4())[:8],
            name=name,
            entity_type=EntityType.COMPANY,
            jurisdiction=jurisdiction,
        )
        self.entities[entity.entity_id] = entity
        return entity
    
    async def find_connections(self, entity_id: str, depth: int = 2) -> list[Relationship]:
        return [r for r in self.relationships
                if r.source_entity == entity_id or r.target_entity == entity_id]
    
    async def build_ownership_chain(self, entity_name: str) -> OwnershipChain:
        entity = await self.lookup_entity(entity_name)
        connections = await self.find_connections(entity.entity_id) if entity else []
        
        return OwnershipChain(
            root_entity=entity.entity_id if entity else "",
            entities=[entity] if entity else [],
            relationships=connections,
            ultimate_beneficial_owners=[],
            chain_depth=0,
            confidence=0.5,
        )
    
    async def add_relationship(self, source: str, target: str,
                              rel_type: RelationshipType,
                              ownership_pct: float = None) -> Relationship:
        rel = Relationship(
            relationship_id=str(uuid.uuid4())[:8],
            source_entity=source,
            target_entity=target,
            relationship_type=rel_type,
            ownership_percentage=ownership_pct,
        )
        self.relationships.append(rel)
        return rel
