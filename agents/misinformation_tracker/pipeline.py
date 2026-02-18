"""Misinformation Tracker Pipeline - Narrative tracking and analysis."""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any
import hashlib
import re
import uuid

from loguru import logger

from core.nlp import OpenEmbeddings, TextProcessor, ClaimExtractor
from core.explainability import AuditTrail, AuditCategory
from agents.misinformation_tracker.schemas import (
    Narrative, SpreadPattern, ClaimCluster,
)


@dataclass
class MutationEvent:
    """A detected mutation in a narrative."""
    mutation_id: str
    original_claim: str
    mutated_claim: str
    mutation_type: str  # keyword_drift, entity_substitution, exaggeration
    similarity_score: float
    detected_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class AmplificationSignal:
    """An amplification signal in narrative spread."""
    platform: str
    instance_count: int
    first_seen: datetime
    last_seen: datetime
    velocity: float  # instances per hour


class ClaimFingerprinter:
    """Generate fingerprints for claim comparison."""

    STOP_WORDS = {
        "the", "a", "an", "is", "are", "was", "were", "be", "been",
        "have", "has", "had", "do", "does", "did", "will", "would",
        "could", "should", "may", "might", "can", "shall", "to", "of",
        "in", "for", "on", "with", "at", "by", "from", "as", "into",
        "and", "or", "but", "not", "that", "this", "it",
    }

    def fingerprint(self, claim: str) -> str:
        """Generate a normalized fingerprint for a claim."""
        words = claim.lower().split()
        content_words = [w for w in words if w not in self.STOP_WORDS]
        normalized = " ".join(sorted(content_words))
        return hashlib.md5(normalized.encode()).hexdigest()[:16]

    def soft_fingerprint(self, claim: str) -> str:
        """Generate a looser fingerprint for fuzzy matching."""
        words = claim.lower().split()
        content_words = [w for w in words if w not in self.STOP_WORDS and len(w) > 3]
        normalized = " ".join(sorted(content_words[:10]))
        return hashlib.md5(normalized.encode()).hexdigest()[:12]


class MutationDetector:
    """Detect mutations between claim variants."""

    def detect_mutations(self, original: str, variant: str) -> list[MutationEvent]:
        """Detect what changed between an original and variant claim."""
        mutations = []

        orig_words = set(original.lower().split())
        var_words = set(variant.lower().split())

        added = var_words - orig_words
        removed = orig_words - var_words

        # Keyword drift
        if added or removed:
            similarity = len(orig_words & var_words) / max(len(orig_words | var_words), 1)
            mutations.append(MutationEvent(
                mutation_id=str(uuid.uuid4())[:8],
                original_claim=original,
                mutated_claim=variant,
                mutation_type="keyword_drift",
                similarity_score=similarity,
            ))

        # Check for number/quantity changes (exaggeration)
        orig_numbers = re.findall(r'\d+', original)
        var_numbers = re.findall(r'\d+', variant)
        if orig_numbers and var_numbers and orig_numbers != var_numbers:
            mutations.append(MutationEvent(
                mutation_id=str(uuid.uuid4())[:8],
                original_claim=original,
                mutated_claim=variant,
                mutation_type="exaggeration",
                similarity_score=0.7,
            ))

        # Entity substitution
        orig_caps = set(re.findall(r'[A-Z][a-z]+(?:\s[A-Z][a-z]+)*', original))
        var_caps = set(re.findall(r'[A-Z][a-z]+(?:\s[A-Z][a-z]+)*', variant))
        if orig_caps != var_caps and (orig_caps - var_caps or var_caps - orig_caps):
            mutations.append(MutationEvent(
                mutation_id=str(uuid.uuid4())[:8],
                original_claim=original,
                mutated_claim=variant,
                mutation_type="entity_substitution",
                similarity_score=0.6,
            ))

        return mutations


class SpreadAnalyzer:
    """Analyze the spread pattern of narratives."""

    def analyze(self, narrative: Narrative,
                observations: list[dict] = None) -> SpreadPattern:
        """Analyze how a narrative has spread."""
        observations = observations or []

        # Calculate velocity
        if len(narrative.variants) > 1:
            time_span = (datetime.utcnow() - narrative.first_seen).total_seconds() / 3600
            velocity = len(narrative.variants) / max(time_span, 1)
        else:
            velocity = 0.0

        # Geographic distribution from observations
        geo_dist: dict[str, int] = {}
        sources: list[dict] = []
        for obs in observations:
            region = obs.get("region", "unknown")
            geo_dist[region] = geo_dist.get(region, 0) + 1
            sources.append({
                "url": obs.get("url", ""),
                "platform": obs.get("platform", "unknown"),
                "timestamp": obs.get("timestamp", datetime.utcnow().isoformat()),
            })

        return SpreadPattern(
            narrative_id=narrative.narrative_id,
            total_instances=narrative.cluster_size,
            earliest_date=narrative.first_seen,
            peak_date=None,
            sources=sources,
            geographic_distribution=geo_dist,
            velocity_score=min(1.0, velocity / 10),
        )


class ClaimClusterer:
    """Cluster similar claims together."""

    def __init__(self, similarity_threshold: float = 0.80):
        self.threshold = similarity_threshold
        self.fingerprinter = ClaimFingerprinter()

    def cluster(self, claims: list[str]) -> list[ClaimCluster]:
        """Group similar claims into clusters."""
        clusters: list[ClaimCluster] = []
        assigned = set()

        for i, claim in enumerate(claims):
            if i in assigned:
                continue

            cluster_members = [claim]
            fp = self.fingerprinter.soft_fingerprint(claim)

            for j, other in enumerate(claims):
                if j <= i or j in assigned:
                    continue
                other_fp = self.fingerprinter.soft_fingerprint(other)
                if fp == other_fp or self._text_similarity(claim, other) > self.threshold:
                    cluster_members.append(other)
                    assigned.add(j)

            assigned.add(i)
            clusters.append(ClaimCluster(
                cluster_id=str(uuid.uuid4())[:8],
                representative_claim=claim,
                member_claims=cluster_members,
                similarity_threshold=self.threshold,
            ))

        return clusters

    def _text_similarity(self, text1: str, text2: str) -> float:
        """Simple Jaccard similarity between two texts."""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        if not words1 or not words2:
            return 0.0
        return len(words1 & words2) / len(words1 | words2)


class MisinformationTrackerPipeline:
    """Full misinformation tracking pipeline."""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.fingerprinter = ClaimFingerprinter()
        self.mutation_detector = MutationDetector()
        self.spread_analyzer = SpreadAnalyzer()
        self.clusterer = ClaimClusterer(
            self.config.get("clustering", {}).get("similarity_threshold", 0.80)
        )
        self.audit = AuditTrail("misinformation_tracker")
        self.narratives: dict[str, Narrative] = {}

    async def process_claim(self, claim: str, source_url: str = "",
                            platform: str = "unknown",
                            timestamp: datetime = None) -> dict:
        """Process an incoming claim through the full pipeline."""
        start_time = datetime.utcnow()
        timestamp = timestamp or datetime.utcnow()

        fingerprint = self.fingerprinter.fingerprint(claim)

        # Check for existing narrative
        existing = self.narratives.get(fingerprint)
        mutations = []

        if existing:
            # Detect mutations
            if claim not in existing.variants:
                mutations = self.mutation_detector.detect_mutations(
                    existing.core_claim, claim,
                )
                existing.variants.append(claim)
                existing.cluster_size += 1
            narrative = existing
        else:
            narrative = Narrative(
                narrative_id=str(uuid.uuid4())[:8],
                fingerprint=fingerprint,
                core_claim=claim,
                variants=[claim],
                first_seen=timestamp,
                origin_hypothesis="Unknown - first observation",
                confidence=0.5,
                cluster_size=1,
            )
            self.narratives[fingerprint] = narrative

        # Analyze spread
        spread = self.spread_analyzer.analyze(narrative)

        duration = (datetime.utcnow() - start_time).total_seconds() * 1000

        self.audit.log(
            operation="process_claim",
            category=AuditCategory.PROCESSING,
            input_summary=f"Claim: {claim[:100]}...",
            output_summary=f"Narrative: {narrative.narrative_id}, mutations: {len(mutations)}",
            duration_ms=duration,
        )

        return {
            "narrative": narrative,
            "mutations": mutations,
            "spread": spread,
            "is_new": not bool(existing),
        }

    async def cluster_all_claims(self) -> list[ClaimCluster]:
        """Cluster all tracked claims."""
        all_claims = []
        for narrative in self.narratives.values():
            all_claims.extend(narrative.variants)

        return self.clusterer.cluster(all_claims)

    async def get_high_velocity_narratives(self,
                                            threshold: float = 0.5) -> list[Narrative]:
        """Get narratives spreading rapidly."""
        high_velocity = []
        for narrative in self.narratives.values():
            spread = self.spread_analyzer.analyze(narrative)
            if spread.velocity_score >= threshold:
                high_velocity.append(narrative)
        return high_velocity
