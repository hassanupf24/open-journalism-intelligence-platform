"""Misinformation Tracker Schemas."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Narrative:
    narrative_id: str
    fingerprint: str
    core_claim: str
    variants: list[str]
    first_seen: datetime
    origin_hypothesis: str
    confidence: float
    cluster_size: int


@dataclass
class SpreadPattern:
    narrative_id: str
    total_instances: int
    earliest_date: datetime
    peak_date: datetime | None
    sources: list[dict]
    geographic_distribution: dict[str, int]
    velocity_score: float


@dataclass
class ClaimCluster:
    cluster_id: str
    representative_claim: str
    member_claims: list[str]
    similarity_threshold: float
    centroid_embedding: list[float] = field(default_factory=list)
