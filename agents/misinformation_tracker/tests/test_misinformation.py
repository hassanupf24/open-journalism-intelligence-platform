"""Tests for Misinformation Tracker Agent."""

import pytest
from agents.misinformation_tracker.schemas import Narrative, SpreadPattern, ClaimCluster
from agents.misinformation_tracker.pipeline import (
    ClaimFingerprinter, MutationDetector, ClaimClusterer,
)
from datetime import datetime


class TestMisinformationSchemas:
    def test_narrative(self):
        n = Narrative(
            narrative_id="n1", fingerprint="abc",
            core_claim="Test claim", variants=["Test claim"],
            first_seen=datetime.utcnow(),
        )
        assert n.core_claim == "Test claim"

    def test_claim_cluster(self):
        c = ClaimCluster(
            cluster_id="c1",
            representative_claim="Main claim",
            member_claims=["Main claim", "Similar claim"],
        )
        assert len(c.member_claims) == 2


class TestClaimFingerprinter:
    def test_same_claim_same_fingerprint(self):
        fp = ClaimFingerprinter()
        assert fp.fingerprint("The cat sat on the mat") == fp.fingerprint("the cat sat on the mat")

    def test_different_claims_different_fingerprint(self):
        fp = ClaimFingerprinter()
        assert fp.fingerprint("Vaccines cause autism") != fp.fingerprint("Earth is flat")


class TestMutationDetector:
    def test_detect_keyword_drift(self):
        detector = MutationDetector()
        mutations = detector.detect_mutations(
            "The president approved the policy",
            "The governor approved the new regulation"
        )
        types = [m.mutation_type for m in mutations]
        assert "keyword_drift" in types

    def test_detect_exaggeration(self):
        detector = MutationDetector()
        mutations = detector.detect_mutations(
            "100 people attended the event",
            "1000 people attended the event"
        )
        types = [m.mutation_type for m in mutations]
        assert "exaggeration" in types


class TestClaimClusterer:
    def test_cluster_similar(self):
        clusterer = ClaimClusterer(similarity_threshold=0.3)
        clusters = clusterer.cluster([
            "vaccines cause autism in children",
            "vaccines cause autism in kids",
            "earth is flat and round",
        ])
        assert len(clusters) >= 1

    def test_cluster_empty(self):
        clusterer = ClaimClusterer()
        clusters = clusterer.cluster([])
        assert len(clusters) == 0
