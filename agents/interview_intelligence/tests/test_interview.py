"""Tests for Interview Intelligence Agent."""

import pytest
from datetime import datetime
from agents.interview_intelligence.schemas import InterviewQuestion, InterviewBrief, QuestionType
from agents.interview_intelligence.pipeline import (
    TimelineReconstructor, ContradictionDetector, QuestionGenerator,
)


class TestInterviewSchemas:
    def test_question(self):
        q = InterviewQuestion(
            question="What happened?",
            topic="events",
            priority=1,
            background="Context",
        )
        assert q.question_type == QuestionType.OPEN_ENDED


class TestTimelineReconstructor:
    def test_extract_dates(self):
        reconstructor = TimelineReconstructor()
        events = reconstructor.extract_timeline(
            "On 2024-01-15 the meeting occurred. Then on 2024-02-20 the report was filed."
        )
        assert len(events) >= 2


class TestContradictionDetector:
    def test_detect_negation(self):
        detector = ContradictionDetector()
        statements = [
            {"text": "I always supported the project from the beginning"},
            {"text": "I never supported the project from the beginning"},
        ]
        contradictions = detector.detect(statements)
        assert len(contradictions) > 0

    def test_no_contradiction(self):
        detector = ContradictionDetector()
        statements = [
            {"text": "The weather was nice today"},
            {"text": "I went for a walk in the park"},
        ]
        contradictions = detector.detect(statements)
        assert len(contradictions) == 0


class TestQuestionGenerator:
    def test_generate_basic(self):
        gen = QuestionGenerator()
        questions = gen.generate(["corruption", "healthcare"])
        assert len(questions) >= 2
        assert all(q.question for q in questions)

    def test_generate_with_contradictions(self):
        from agents.interview_intelligence.schemas import Contradiction
        gen = QuestionGenerator()
        contra = Contradiction(
            statement_1="I never met them",
            source_1="Interview A",
            statement_2="We met several times",
            source_2="Interview B",
            description="Meeting contradiction",
        )
        questions = gen.generate(["topic"], contradictions=[contra])
        accountability = [q for q in questions if q.question_type == QuestionType.ACCOUNTABILITY]
        assert len(accountability) > 0
