"""Tests for core scoring module."""

import pytest
from core.scoring import CredibilityScorer, RelevanceScorer, CompositeScorer


class TestCredibilityScorer:
    """Test credibility scoring functionality."""
    
    def test_score_basic(self):
        scorer = CredibilityScorer()
        result = scorer.score(
            entity_id="test123",
            entity_name="Dr. Test",
            features={
                "publication_count": 50,
                "h_index": 20,
                "total_citations": 1000,
            }
        )
        
        assert result.entity_name == "Dr. Test"
        assert 0 <= result.final_score <= 1
        assert len(result.feature_contributions) > 0
    
    def test_score_with_evidence(self):
        scorer = CredibilityScorer()
        result = scorer.score(
            entity_id="test456",
            entity_name="Prof. Example",
            features={"publication_count": 100, "h_index": 30},
            evidence_links={
                "publication_count": ["https://example.com/profile"],
                "h_index": ["https://example.com/metrics"],
            }
        )
        
        assert result.evidence_count == 2
        assert result.confidence > 0
    
    def test_low_data_uncertainty(self):
        scorer = CredibilityScorer(min_evidence_threshold=5)
        result = scorer.score(
            entity_id="test789",
            entity_name="Unknown Person",
            features={"publication_count": 1},
            evidence_links={"publication_count": ["https://example.com"]},
        )
        
        assert len(result.uncertainty_reasons) > 0


class TestRelevanceScorer:
    """Test relevance scoring functionality."""
    
    def test_keyword_overlap(self):
        scorer = RelevanceScorer()
        result = scorer.score(
            query="climate change policy",
            target_id="doc1",
            target_text="This paper discusses climate change and its policy implications.",
        )
        
        assert result.keyword_overlap > 0
        assert result.final_score > 0
    
    def test_ranking(self):
        scorer = RelevanceScorer()
        targets = [
            {"id": "1", "text": "Unrelated content about cooking recipes"},
            {"id": "2", "text": "Climate change impacts on agriculture"},
            {"id": "3", "text": "Climate policy recommendations for governments"},
        ]
        
        results = scorer.rank("climate policy", targets)
        
        assert len(results) == 3
        # Results should be sorted by score
        assert results[0].final_score >= results[1].final_score


class TestCompositeScorer:
    """Test composite scoring functionality."""
    
    def test_weighted_average(self):
        scorer = CompositeScorer(
            weights={"a": 0.5, "b": 0.5},
            normalization="weighted_average",
        )
        
        result = scorer.score(
            entity_id="test",
            scores={
                "a": (0.8, "Score A explanation"),
                "b": (0.6, "Score B explanation"),
            }
        )
        
        assert result.final_score == pytest.approx(0.7, 0.01)
        assert len(result.components) == 2
