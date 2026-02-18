"""Ethics & Bias Auditor Agent."""

from dataclasses import dataclass, field
from enum import Enum


class IssueSeverity(Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class BiasIssue:
    issue_type: str
    severity: IssueSeverity
    description: str
    location: str
    suggestion: str


@dataclass
class AuditResult:
    overall_score: float
    source_diversity_score: float
    perspective_balance_score: float
    issues: list[BiasIssue]
    recommendations: list[str]
    audited_word_count: int


class EthicsBiasAuditorAgent:
    """Check drafts for bias, sourcing gaps, and ethical red flags."""
    
    # Loaded terms to flag
    LOADED_TERMS = ["allegedly", "claims", "admits", "slammed", "blasted"]
    
    def __init__(self):
        pass
    
    async def audit_text(self, text: str,
                        source_list: list[str] = None) -> AuditResult:
        issues = []
        
        # Check for loaded language
        text_lower = text.lower()
        for term in self.LOADED_TERMS:
            if term in text_lower:
                issues.append(BiasIssue(
                    issue_type="loaded_language",
                    severity=IssueSeverity.LOW,
                    description=f"Potentially loaded term: '{term}'",
                    location=f"Contains '{term}'",
                    suggestion=f"Consider more neutral alternatives to '{term}'",
                ))
        
        # Source diversity
        source_count = len(source_list) if source_list else 0
        source_score = min(1.0, source_count / 5)
        
        if source_count < 2:
            issues.append(BiasIssue(
                issue_type="insufficient_sourcing",
                severity=IssueSeverity.HIGH,
                description="Story relies on fewer than 2 sources",
                location="Overall",
                suggestion="Add additional independent sources",
            ))
        
        recommendations = []
        if source_score < 0.6:
            recommendations.append("Add more diverse sources")
        if issues:
            recommendations.append("Review flagged issues before publication")
        
        return AuditResult(
            overall_score=max(0, 1.0 - len(issues) * 0.1),
            source_diversity_score=source_score,
            perspective_balance_score=0.7,  # Placeholder
            issues=issues,
            recommendations=recommendations,
            audited_word_count=len(text.split()),
        )
