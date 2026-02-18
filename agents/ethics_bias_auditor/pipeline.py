"""Ethics & Bias Auditor Pipeline - Content analysis for bias and ethics."""

from datetime import datetime
import re
import uuid

from loguru import logger

from core.nlp import TextProcessor, EntityExtractor
from core.explainability import AuditTrail, AuditCategory
from agents.ethics_bias_auditor.schemas import (
    BiasIssue, StakeholderAnalysis, AuditResult,
    IssueSeverity, IssueCategory,
)


class LoadedLanguageDetector:
    """Detect loaded or biased language."""

    LOADED_TERMS = {
        "allegedly": ("loaded_language", IssueSeverity.LOW),
        "claims": ("loaded_language", IssueSeverity.LOW),
        "admits": ("loaded_language", IssueSeverity.MEDIUM),
        "slammed": ("sensationalism", IssueSeverity.MEDIUM),
        "blasted": ("sensationalism", IssueSeverity.MEDIUM),
        "controversial": ("framing_bias", IssueSeverity.LOW),
        "radical": ("framing_bias", IssueSeverity.MEDIUM),
        "extreme": ("framing_bias", IssueSeverity.MEDIUM),
        "regime": ("framing_bias", IssueSeverity.MEDIUM),
        "scheme": ("framing_bias", IssueSeverity.MEDIUM),
        "shocking": ("sensationalism", IssueSeverity.MEDIUM),
        "explosive": ("sensationalism", IssueSeverity.MEDIUM),
        "bombshell": ("sensationalism", IssueSeverity.HIGH),
    }

    NEUTRAL_ALTERNATIVES = {
        "admits": "said, stated, acknowledged",
        "slammed": "criticized, disagreed with",
        "blasted": "criticized, questioned",
        "regime": "government, administration",
        "scheme": "plan, program, initiative",
        "shocking": "significant, notable",
        "explosive": "important, significant",
        "bombshell": "major development, significant finding",
    }

    def detect(self, text: str) -> list[BiasIssue]:
        issues = []
        text_lower = text.lower()
        words = text_lower.split()

        for term, (issue_type, severity) in self.LOADED_TERMS.items():
            if term in text_lower:
                count = words.count(term)
                alternative = self.NEUTRAL_ALTERNATIVES.get(term, "a more neutral term")
                issues.append(BiasIssue(
                    issue_type=IssueCategory(issue_type) if issue_type in [e.value for e in IssueCategory] else IssueCategory.LOADED_LANGUAGE,
                    severity=severity,
                    description=f"Potentially loaded term: '{term}' (used {count} time{'s' if count > 1 else ''})",
                    location=f"Contains '{term}'",
                    suggestion=f"Consider using {alternative}",
                    evidence=f"Term '{term}' found {count} time(s)",
                ))

        return issues


class SourceDiversityAnalyzer:
    """Analyze source diversity in content."""

    def analyze(self, text: str, source_list: list[str] = None) -> tuple[float, list[BiasIssue]]:
        """Analyze source diversity. Returns (score, issues)."""
        issues = []
        source_count = len(source_list) if source_list else 0

        # Count quote marks as proxy for sourcing
        quote_count = text.count('"') // 2
        attribution_words = sum(1 for w in ["said", "stated", "according", "told", "reported"]
                                if w in text.lower())

        effective_sources = max(source_count, min(quote_count, attribution_words))
        score = min(1.0, effective_sources / 5)

        if effective_sources < 2:
            issues.append(BiasIssue(
                issue_type=IssueCategory.INSUFFICIENT_SOURCING,
                severity=IssueSeverity.HIGH,
                description=f"Story relies on {effective_sources} source(s) - minimum 2 recommended",
                location="Overall",
                suggestion="Add additional independent sources for balance",
                evidence=f"Detected {effective_sources} attributed sources",
            ))

        if source_list and len(set(source_list)) < len(source_list):
            issues.append(BiasIssue(
                issue_type=IssueCategory.INSUFFICIENT_SOURCING,
                severity=IssueSeverity.MEDIUM,
                description="Duplicate sources detected",
                location="Source list",
                suggestion="Replace duplicate sources with independent ones",
            ))

        return score, issues


class PerspectiveBalanceAnalyzer:
    """Analyze whether multiple perspectives are represented."""

    PERSPECTIVE_MARKERS = {
        "however": 0.2, "but": 0.1, "on the other hand": 0.3,
        "critics say": 0.3, "opponents argue": 0.3,
        "supporters say": 0.2, "proponents argue": 0.2,
        "while some": 0.2, "others believe": 0.2,
        "in contrast": 0.2, "alternatively": 0.2,
        "disagree": 0.1, "counter": 0.1,
    }

    def analyze(self, text: str) -> tuple[float, list[BiasIssue]]:
        issues = []
        text_lower = text.lower()

        perspective_score = 0.0
        for marker, weight in self.PERSPECTIVE_MARKERS.items():
            if marker in text_lower:
                perspective_score += weight

        score = min(1.0, perspective_score)

        if score < 0.3:
            issues.append(BiasIssue(
                issue_type=IssueCategory.PERSPECTIVE_IMBALANCE,
                severity=IssueSeverity.MEDIUM,
                description="Limited counter-perspectives detected",
                location="Overall",
                suggestion="Include opposing viewpoints or alternative interpretations",
                evidence=f"Perspective balance score: {score:.2f}",
            ))

        return score, issues


class StakeholderMapper:
    """Map stakeholders mentioned in content."""

    POSITIVE_WORDS = {"praised", "commended", "supported", "helped", "achieved", "succeeded"}
    NEGATIVE_WORDS = {"criticized", "condemned", "failed", "accused", "blamed", "denied"}

    def map_stakeholders(self, text: str, entities: list = None) -> list[StakeholderAnalysis]:
        """Extract and analyze stakeholder representation."""
        stakeholders = []

        # Use entity names if provided
        names = []
        if entities:
            names = [e.text for e in entities if hasattr(e, 'entity_type')
                     and e.entity_type in ('PERSON', 'ORG')]

        # Fallback: extract capitalized names
        if not names:
            names = list(set(re.findall(r'[A-Z][a-z]+(?:\s[A-Z][a-z]+)+', text)))

        for name in names[:10]:
            # Count mentions
            mention_count = text.count(name)
            if mention_count == 0:
                continue

            # Analyze sentiment context
            sentences = [s for s in text.split('.') if name in s]
            sentiment = self._analyze_sentiment(sentences)

            # Count quotes
            quote_count = sum(1 for s in sentences if '"' in s)

            stakeholders.append(StakeholderAnalysis(
                stakeholder=name,
                mention_count=mention_count,
                sentiment=sentiment,
                quote_count=quote_count,
                representation_score=min(1.0, mention_count / 5),
            ))

        return stakeholders

    def _analyze_sentiment(self, sentences: list[str]) -> str:
        text = " ".join(sentences).lower()
        pos = sum(1 for w in self.POSITIVE_WORDS if w in text)
        neg = sum(1 for w in self.NEGATIVE_WORDS if w in text)
        if pos > neg:
            return "positive"
        elif neg > pos:
            return "negative"
        return "neutral"


class EthicsBiasAuditorPipeline:
    """Full ethics and bias audit pipeline."""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.language_detector = LoadedLanguageDetector()
        self.source_analyzer = SourceDiversityAnalyzer()
        self.perspective_analyzer = PerspectiveBalanceAnalyzer()
        self.stakeholder_mapper = StakeholderMapper()
        self.audit = AuditTrail("ethics_bias_auditor")

    async def audit_text(self, text: str,
                         source_list: list[str] = None) -> AuditResult:
        """Run full bias and ethics audit on text."""
        start_time = datetime.utcnow()
        all_issues = []

        # Language analysis
        language_issues = self.language_detector.detect(text)
        all_issues.extend(language_issues)
        language_score = max(0, 1.0 - len(language_issues) * 0.1)

        # Source diversity
        source_score, source_issues = self.source_analyzer.analyze(text, source_list)
        all_issues.extend(source_issues)

        # Perspective balance
        perspective_score, perspective_issues = self.perspective_analyzer.analyze(text)
        all_issues.extend(perspective_issues)

        # Stakeholder mapping
        stakeholders = self.stakeholder_mapper.map_stakeholders(text)

        # Calculate overall score
        overall = (
            source_score * 0.30 +
            perspective_score * 0.25 +
            language_score * 0.25 +
            min(1.0, len(stakeholders) / 3) * 0.20
        )

        # Generate recommendations
        recommendations = self._generate_recommendations(
            all_issues, source_score, perspective_score, language_score, stakeholders,
        )

        duration = (datetime.utcnow() - start_time).total_seconds() * 1000
        self.audit.log(
            operation="audit_text",
            category=AuditCategory.PROCESSING,
            input_summary=f"Text: {len(text)} chars, {len(text.split())} words",
            output_summary=f"Score: {overall:.2f}, issues: {len(all_issues)}",
            duration_ms=duration,
        )

        return AuditResult(
            overall_score=overall,
            source_diversity_score=source_score,
            perspective_balance_score=perspective_score,
            language_neutrality_score=language_score,
            issues=all_issues,
            stakeholders=stakeholders,
            recommendations=recommendations,
            audited_word_count=len(text.split()),
        )

    def _generate_recommendations(self, issues, source_score, perspective_score,
                                   language_score, stakeholders) -> list[str]:
        recommendations = []
        if source_score < 0.6:
            recommendations.append("Add more diverse, independent sources")
        if perspective_score < 0.4:
            recommendations.append("Include counter-perspectives or opposing viewpoints")
        if language_score < 0.7:
            recommendations.append("Review flagged language for neutral alternatives")
        if len(stakeholders) < 2:
            recommendations.append("Ensure affected stakeholders are represented")

        high_issues = [i for i in issues if i.severity == IssueSeverity.HIGH]
        if high_issues:
            recommendations.append(f"Address {len(high_issues)} high-severity issue(s) before publication")
        if not recommendations:
            recommendations.append("Content meets basic ethical standards")
        return recommendations
