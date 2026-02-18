"""Tests for Money Trail Agent."""

import pytest
from agents.money_trail.schemas import Entity, Relationship, OwnershipChain, EntityType, RelationshipType
from agents.money_trail.pipeline import OwnershipAnalyzer, NetworkGraphBuilder


class TestMoneyTrailSchemas:
    def test_entity_creation(self):
        entity = Entity(
            entity_id="e1", name="Test Corp",
            entity_type=EntityType.COMPANY,
            jurisdiction="US",
        )
        assert entity.name == "Test Corp"
        assert entity.entity_type == EntityType.COMPANY

    def test_relationship(self):
        rel = Relationship(
            source_entity="e1", target_entity="e2",
            relationship_type=RelationshipType.OWNS,
            ownership_percentage=51.0,
        )
        assert rel.ownership_percentage == 51.0

    def test_ownership_chain(self):
        chain = OwnershipChain(
            root_entity="e1", entities=[], relationships=[],
            ultimate_beneficial_owners=["p1"],
            chain_depth=3, confidence=0.8,
        )
        assert chain.confidence == 0.8
        assert "p1" in chain.ultimate_beneficial_owners


class TestOwnershipAnalyzer:
    def test_trace_empty(self):
        analyzer = OwnershipAnalyzer()
        chain = analyzer.trace_ownership("e1", {}, [])
        assert chain.root_entity == "e1"
        assert chain.confidence <= 0.5

    def test_detect_no_cycles(self):
        analyzer = OwnershipAnalyzer()
        entities = {"e1": Entity("e1", "A", EntityType.COMPANY)}
        cycles = analyzer.detect_circular_ownership(entities, [])
        assert len(cycles) == 0


class TestNetworkGraphBuilder:
    def test_build_empty(self):
        builder = NetworkGraphBuilder()
        analysis = builder.build_graph({}, [])
        assert analysis.total_relationships == 0
        assert len(analysis.nodes) == 0

    def test_mermaid_empty(self):
        builder = NetworkGraphBuilder()
        result = builder.to_mermaid({}, [])
        assert "graph TD" in result
