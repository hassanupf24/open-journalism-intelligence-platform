"""Tests for Story Angle Generator Agent."""

import pytest
from agents.story_angle_generator.schemas import StoryAngle, AngleSet, AngleType
from agents.story_angle_generator.pipeline import AngleTemplateEngine


class TestAngleSchemas:
    def test_story_angle(self):
        angle = StoryAngle(
            angle_id="a1", headline="Test Headline",
            description="Test desc", angle_type=AngleType.INVESTIGATIVE,
            uniqueness_score=0.8, data_hooks=["public data"],
            potential_sources=["experts"], related_topics=["topic"],
        )
        assert angle.uniqueness_score == 0.8


class TestAngleTemplateEngine:
    def test_generate_basic(self):
        engine = AngleTemplateEngine()
        angles = engine.generate("climate change", count=5)
        assert len(angles) == 5
        assert all(a.headline for a in angles)

    def test_generate_specific_types(self):
        engine = AngleTemplateEngine()
        angles = engine.generate(
            "healthcare policy",
            angle_types=[AngleType.ACCOUNTABILITY],
            count=3,
        )
        assert len(angles) > 0
        assert all(a.angle_type == AngleType.ACCOUNTABILITY for a in angles)

    def test_generate_with_context(self):
        engine = AngleTemplateEngine()
        angles = engine.generate("education", context="Recent budget cuts", count=3)
        assert len(angles) > 0
        assert any("Context:" in a.description for a in angles)

    def test_key_questions_generated(self):
        engine = AngleTemplateEngine()
        angles = engine.generate("corruption", count=3)
        assert all(len(a.key_questions) > 0 for a in angles)
