"""Misinformation Tracker Agent."""

from datetime import datetime
import uuid
import hashlib
from agents.misinformation_tracker.schemas import Narrative, SpreadPattern, ClaimCluster
from core.nlp import OpenEmbeddings


class MisinformationTrackerAgent:
    """Track the spread of false narratives using network analysis."""
    
    def __init__(self):
        self.narratives: dict[str, Narrative] = {}
        self.clusters: dict[str, ClaimCluster] = {}
    
    def _fingerprint(self, claim: str) -> str:
        normalized = " ".join(claim.lower().split())
        return hashlib.md5(normalized.encode()).hexdigest()[:12]
    
    async def track_claim(self, claim: str, source_url: str = "",
                         timestamp: datetime = None) -> Narrative:
        fingerprint = self._fingerprint(claim)
        
        if fingerprint in self.narratives:
            narrative = self.narratives[fingerprint]
            if claim not in narrative.variants:
                narrative.variants.append(claim)
                narrative.cluster_size += 1
            return narrative
        
        narrative = Narrative(
            narrative_id=str(uuid.uuid4())[:8],
            fingerprint=fingerprint,
            core_claim=claim,
            variants=[claim],
            first_seen=timestamp or datetime.utcnow(),
            origin_hypothesis="Unknown",
            confidence=0.5,
            cluster_size=1,
        )
        self.narratives[fingerprint] = narrative
        return narrative
    
    async def analyze_spread(self, narrative_id: str) -> SpreadPattern | None:
        for n in self.narratives.values():
            if n.narrative_id == narrative_id:
                return SpreadPattern(
                    narrative_id=narrative_id,
                    total_instances=n.cluster_size,
                    earliest_date=n.first_seen,
                    peak_date=None,
                    sources=[],
                    geographic_distribution={},
                    velocity_score=0.0,
                )
        return None
    
    async def get_active_narratives(self) -> list[Narrative]:
        return list(self.narratives.values())
