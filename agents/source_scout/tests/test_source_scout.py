"""Source Scout Tests."""

import pytest
from datetime import datetime
from agents.source_scout.schemas import (
    Source, SourceCredibility, TopicalRelevance, ExpertiseLevel,
    SourceSearchRequest, SourceSearchResult
)


class TestSourceSchemas:
    """Test source data schemas."""
    
    def test_source_creation(self):
        """Test creating a source."""
        credibility = SourceCredibility(
            overall_score=0.75,
            confidence=0.8,
            dimension_scores={"expertise": 0.8, "track_record": 0.7},
            feature_contributions=[],
            evidence_links=["https://example.com"],
            uncertainty_reasons=[],
        )
        
        relevance = TopicalRelevance(
            score=0.65,
            matched_keywords=["climate"],
            matched_topics=["climate science"],
            semantic_similarity=0.6,
            explanation="Matched 1 topic",
        )
        
        source = Source(
            source_id="test123",
            name="Dr. Test Person",
            orcid="0000-0001-2345-6789",
            current_affiliation="Test University",
            expertise_areas=["climate science"],
            expertise_level=ExpertiseLevel.ESTABLISHED,
            publication_count=50,
            citation_count=1000,
            h_index=20,
            credibility=credibility,
            relevance=relevance,
            contact_info={},
            evidence_urls=["https://example.com"],
        )
        
        assert source.name == "Dr. Test Person"
        assert source.combined_score == 0.75 * 0.6 + 0.65 * 0.4
    
    def test_source_explanation(self):
        """Test source explanation generation."""
        credibility = SourceCredibility(
            overall_score=0.75,
            confidence=0.8,
            dimension_scores={"expertise": 0.8},
            feature_contributions=[],
            evidence_links=[],
            uncertainty_reasons=["Limited data"],
        )
        
        relevance = TopicalRelevance(
            score=0.65, matched_keywords=[], matched_topics=[],
            semantic_similarity=0.6, explanation="Test",
        )
        
        source = Source(
            source_id="test", name="Test", orcid=None,
            current_affiliation="Test Uni",
            expertise_areas=[], expertise_level=ExpertiseLevel.EMERGING,
            publication_count=10, citation_count=50, h_index=5,
            credibility=credibility, relevance=relevance,
            contact_info={}, evidence_urls=[],
        )
        
        explanation = source.get_explanation()
        assert "Test" in explanation
        assert "0.75" in explanation


class TestSearchRequest:
    """Test search request validation."""
    
    def test_default_request(self):
        """Test default request creation."""
        request = SourceSearchRequest(topic="climate change")
        assert request.topic == "climate change"
        assert request.max_results == 20
        assert request.min_publications == 3
