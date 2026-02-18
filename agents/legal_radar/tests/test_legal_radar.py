"""Tests for Legal Radar Agent."""

import pytest
from agents.legal_radar.schemas import LegalCase, CaseType, CaseStatus
from agents.legal_radar.pipeline import CaseClassifier, TrendDetector


class TestLegalSchemas:
    def test_legal_case(self):
        case = LegalCase(
            case_id="c1",
            title="State v. Doe",
            case_type=CaseType.CRIMINAL,
            status=CaseStatus.PENDING,
            court="District Court",
            parties=["State", "John Doe"],
        )
        assert case.case_type == CaseType.CRIMINAL


class TestCaseClassifier:
    def test_classify_criminal(self):
        classifier = CaseClassifier()
        result = classifier.classify("Criminal prosecution of defendant", "")
        assert result == CaseType.CRIMINAL

    def test_classify_regulatory(self):
        classifier = CaseClassifier()
        result = classifier.classify("SEC enforcement action for compliance violation", "")
        assert result == CaseType.REGULATORY

    def test_score_significance(self):
        classifier = CaseClassifier()
        case = LegalCase(
            case_id="c1", title="Test", case_type=CaseType.CRIMINAL,
            status=CaseStatus.FILED, court="DC", parties=["A", "B", "C"],
        )
        score = classifier.score_significance(case)
        assert 0.0 <= score <= 1.0


class TestTrendDetector:
    def test_detect_filing_surge(self):
        detector = TrendDetector()
        cases = [
            LegalCase(f"c{i}", "Test", CaseType.CRIMINAL, CaseStatus.PENDING, "Court", ["A"])
            for i in range(5)
        ]
        trends = detector.detect(cases)
        assert any(t.trend_type == "filing_surge" for t in trends)

    def test_detect_entity_clustering(self):
        detector = TrendDetector()
        cases = [
            LegalCase("c1", "Test 1", CaseType.CIVIL, CaseStatus.PENDING, "Court", ["Acme Corp"]),
            LegalCase("c2", "Test 2", CaseType.CIVIL, CaseStatus.PENDING, "Court", ["Acme Corp"]),
        ]
        trends = detector.detect(cases)
        assert any(t.trend_type == "entity_clustering" for t in trends)
