"""Tests for Whistleblower Intake Agent."""

import pytest
from agents.whistleblower_intake.schemas import (
    SecureSubmission, SubmissionStatus, TipPriority, TipCategory,
)
from agents.whistleblower_intake.pipeline import (
    ContentSanitizer, PriorityClassifier,
)
from datetime import datetime


class TestWhistleblowerSchemas:
    def test_submission_status(self):
        assert SubmissionStatus.RECEIVED.value == "received"
        assert SubmissionStatus.VERIFIED.value == "verified"

    def test_secure_submission(self):
        sub = SecureSubmission(
            submission_id="s1", content_hash="abc",
            encrypted=True, metadata_stripped=True,
            received_at=datetime.utcnow(), word_count=100,
        )
        assert sub.encrypted is True
        assert sub.priority == TipPriority.MEDIUM


class TestPriorityClassifier:
    def test_classify_critical(self):
        classifier = PriorityClassifier()
        result = classifier.classify_priority("imminent danger to life-threatening situation")
        assert result == TipPriority.CRITICAL

    def test_classify_high(self):
        classifier = PriorityClassifier()
        result = classifier.classify_priority("systematic corruption with evidence")
        assert result == TipPriority.HIGH

    def test_classify_low(self):
        classifier = PriorityClassifier()
        result = classifier.classify_priority("general feedback about company")
        assert result == TipPriority.LOW

    def test_classify_category_fraud(self):
        classifier = PriorityClassifier()
        result = classifier.classify_category("financial fraud and embezzlement of money")
        assert result == TipCategory.FRAUD

    def test_classify_category_other(self):
        classifier = PriorityClassifier()
        result = classifier.classify_category("general information")
        assert result == TipCategory.OTHER
