"""Money Trail Schemas."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class EntityType(Enum):
    COMPANY = "company"
    PERSON = "person"
    TRUST = "trust"
    FUND = "fund"
    GOVERNMENT = "government"


class RelationshipType(Enum):
    OWNS = "owns"
    DIRECTS = "directs"
    CONTROLS = "controls"
    RELATED_TO = "related_to"


@dataclass
class Entity:
    entity_id: str
    name: str
    entity_type: EntityType
    jurisdiction: str | None = None
    registration_number: str | None = None
    incorporation_date: datetime | None = None
    status: str = "active"
    source_urls: list[str] = field(default_factory=list)


@dataclass
class Relationship:
    relationship_id: str
    source_entity: str
    target_entity: str
    relationship_type: RelationshipType
    ownership_percentage: float | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None
    evidence_urls: list[str] = field(default_factory=list)


@dataclass
class OwnershipChain:
    root_entity: str
    entities: list[Entity]
    relationships: list[Relationship]
    ultimate_beneficial_owners: list[str]
    chain_depth: int
    confidence: float
    
    def to_mermaid(self) -> str:
        lines = ["graph TD"]
        for rel in self.relationships:
            pct = f" ({rel.ownership_percentage}%)" if rel.ownership_percentage else ""
            lines.append(f"    {rel.source_entity} -->|{rel.relationship_type.value}{pct}| {rel.target_entity}")
        return "\n".join(lines)
