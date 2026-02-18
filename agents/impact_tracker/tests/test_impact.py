"""Tests for Impact Tracker Agent."""

import pytest
import asyncio
from datetime import datetime
from agents.impact_tracker.schemas import ImpactEvent, StoryImpactReport, ImpactType, ImpactLevel
from agents.impact_tracker.pipeline import ImpactScorer, ImpactDetector, ImpactTrackerPipeline


class TestImpactSchemas:
    def test_impact_event(self):
        event = ImpactEvent(
            event_id="i1", story_id="s1",
            impact_type=ImpactType.POLICY_CHANGE,
            impact_level=ImpactLevel.SIGNIFICANT,
            description="New regulation enacted",
            date_observed=datetime.utcnow(),
        )
        assert event.impact_type == ImpactType.POLICY_CHANGE


class TestImpactScorer:
    def test_score_empty(self):
        scorer = ImpactScorer()
        assert scorer.score([]) == 0.0

    def test_score_high_impact(self):
        scorer = ImpactScorer()
        events = [
            ImpactEvent("i1", "s1", ImpactType.POLICY_CHANGE, ImpactLevel.TRANSFORMATIVE,
                        "Major reform", datetime.utcnow(), attribution_confidence=0.9),
        ]
        score = scorer.score(events)
        assert score > 0.5

    def test_score_low_impact(self):
        scorer = ImpactScorer()
        events = [
            ImpactEvent("i1", "s1", ImpactType.CORRECTION, ImpactLevel.MINOR,
                        "Small fix", datetime.utcnow(), attribution_confidence=0.3),
        ]
        score = scorer.score(events)
        assert score < 0.3


class TestImpactDetector:
    def test_detect_policy_change(self):
        detector = ImpactDetector()
        events = detector.detect_from_text(
            "Following our report, a policy change was announced", "s1"
        )
        types = [e.impact_type for e in events]
        assert ImpactType.POLICY_CHANGE in types

    def test_detect_resignation(self):
        detector = ImpactDetector()
        events = detector.detect_from_text(
            "The CEO resigned after the story was published", "s1"
        )
        types = [e.impact_type for e in events]
        assert ImpactType.RESIGNATION in types

    def test_no_impact(self):
        detector = ImpactDetector()
        events = detector.detect_from_text("A normal day at the office.", "s1")
        assert len(events) == 0


class TestImpactTrackerPipeline:
    def test_register_story(self):
        pipeline = ImpactTrackerPipeline()
        report = asyncio.get_event_loop().run_until_complete(
            pipeline.register_story("Test Story")
        )
        assert report.story_title == "Test Story"
        assert report.overall_impact_score == 0.0
