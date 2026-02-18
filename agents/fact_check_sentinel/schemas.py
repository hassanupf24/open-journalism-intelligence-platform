"""Fact-Check Sentinel Schemas."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class Verdict(Enum):
    SUPPORTED = "supported"
    PARTIALLY_SUPPORTED = "partially_supported"
    NOT_SUPPORTED = "not_supported"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    UNVERIFIABLE = "unverifiable"


@dataclass
class EvidenceItem:
    source_name: str
    source_url: str
    source_type: str  # academic, government, news, etc.
    relevance_score: float
    supporting: bool
    excerpt: str
    retrieved_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ClaimVerification:
    claim_text: str
    claim_id: str
    verdict: Verdict
    confidence: float
    evidence_items: list[EvidenceItem]
    reasoning_chain: list[str]
    source_count: int
    verification_time_ms: float
    verified_at: datetime = field(default_factory=datetime.utcnow)
    
    def get_explanation(self) -> str:
        lines = [
            f"## Claim Verification",
            f"**Claim**: {self.claim_text}",
            f"**Verdict**: {self.verdict.value.replace('_', ' ').title()}",
            f"**Confidence**: {self.confidence:.0%}",
            "",
            "### Reasoning",
        ]
        for i, step in enumerate(self.reasoning_chain, 1):
            lines.append(f"{i}. {step}")
        
        lines.append("\n### Evidence")
        for ev in self.evidence_items[:5]:
            icon = "✓" if ev.supporting else "✗"
            lines.append(f"- {icon} [{ev.source_name}]({ev.source_url})")
            lines.append(f"  > {ev.excerpt[:100]}...")
        
        return "\n".join(lines)


@dataclass
class FactCheckRequest:
    text: str
    extract_claims: bool = True
    sources_to_check: list[str] = field(default_factory=list)
    min_confidence: float = 0.3
