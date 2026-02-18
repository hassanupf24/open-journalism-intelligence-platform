"""Tests for Local News Gap Finder Agent."""

import pytest
from agents.local_news_gap_finder.schemas import CoverageGap, RegionAnalysis, GapType
from agents.local_news_gap_finder.pipeline import PublicDataAnalyzer, CoverageScorer


class TestGapSchemas:
    def test_coverage_gap(self):
        gap = CoverageGap(
            gap_id="g1", location="Springfield",
            gap_type=GapType.EDUCATION, severity_score=0.7,
            population_affected=50000, relevant_issues=["school funding"],
            story_opportunities=["Investigate funding"],
        )
        assert gap.severity_score == 0.7


class TestPublicDataAnalyzer:
    def test_analyze_region(self):
        analyzer = PublicDataAnalyzer()
        gaps = analyzer.analyze_region("Springfield")
        assert len(gaps) > 0
        assert all(isinstance(g, CoverageGap) for g in gaps)

    def test_story_ideas_generated(self):
        analyzer = PublicDataAnalyzer()
        gaps = analyzer.analyze_region("Springfield")
        stories = []
        for g in gaps:
            stories.extend(g.story_opportunities)
        assert len(stories) > 0


class TestCoverageScorer:
    def test_no_gaps_full_coverage(self):
        scorer = CoverageScorer()
        assert scorer.score([]) == 1.0

    def test_severe_gaps_low_coverage(self):
        scorer = CoverageScorer()
        gaps = [
            CoverageGap("g1", "Test", GapType.EDUCATION, 0.9, 10000, [], []),
            CoverageGap("g2", "Test", GapType.HEALTHCARE, 0.8, 20000, [], []),
        ]
        score = scorer.score(gaps)
        assert score < 0.3
