"""Tests for Ethics & Bias Auditor Agent."""

import pytest
from agents.ethics_bias_auditor.schemas import AuditResult, BiasIssue, IssueSeverity, IssueCategory
from agents.ethics_bias_auditor.pipeline import (
    LoadedLanguageDetector, SourceDiversityAnalyzer, PerspectiveBalanceAnalyzer,
)


class TestEthicsSchemas:
    def test_bias_issue(self):
        issue = BiasIssue(
            issue_type=IssueCategory.LOADED_LANGUAGE,
            severity=IssueSeverity.MEDIUM,
            description="Loaded term detected",
            location="Paragraph 1",
            suggestion="Use neutral language",
        )
        assert issue.severity == IssueSeverity.MEDIUM


class TestLoadedLanguageDetector:
    def test_detect_loaded_terms(self):
        detector = LoadedLanguageDetector()
        issues = detector.detect("The politician slammed the new policy as a bombshell revelation.")
        assert len(issues) > 0
        types = [i.description for i in issues]
        assert any("slammed" in t for t in types)

    def test_clean_text(self):
        detector = LoadedLanguageDetector()
        issues = detector.detect("The official discussed the new policy.")
        assert len(issues) == 0


class TestSourceDiversityAnalyzer:
    def test_low_sourcing(self):
        analyzer = SourceDiversityAnalyzer()
        score, issues = analyzer.analyze("A story without attribution.")
        assert score < 0.5
        assert len(issues) > 0

    def test_good_sourcing(self):
        analyzer = SourceDiversityAnalyzer()
        score, issues = analyzer.analyze(
            'Smith said "quote." Jones stated "counter." According to records, data shows.',
            source_list=["Smith", "Jones", "Records"],
        )
        assert score >= 0.4


class TestPerspectiveBalance:
    def test_balanced_text(self):
        analyzer = PerspectiveBalanceAnalyzer()
        score, issues = analyzer.analyze(
            "Supporters say the policy will help. However, critics say it could harm. "
            "On the other hand, others believe it has merit."
        )
        assert score > 0.3

    def test_one_sided_text(self):
        analyzer = PerspectiveBalanceAnalyzer()
        score, issues = analyzer.analyze("The policy is clearly the best option available.")
        assert score < 0.3
