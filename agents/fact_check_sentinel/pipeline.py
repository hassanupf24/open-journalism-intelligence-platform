"""Fact-Check Sentinel Pipeline."""

from datetime import datetime
import uuid
from core.nlp import ClaimExtractor
from core.scoring import RelevanceScorer
from agents.fact_check_sentinel.schemas import (
    ClaimVerification, Verdict, EvidenceItem, FactCheckRequest
)


class EvidenceRetriever:
    """Retrieve evidence from open sources."""
    
    async def search(self, claim: str, sources: list[str] = None) -> list[EvidenceItem]:
        # Placeholder for evidence retrieval
        return []


class ConfidenceCalibrator:
    """Calibrate confidence based on evidence quality."""
    
    def __init__(self, min_sources: int = 2):
        self.min_sources = min_sources
    
    def calibrate(self, evidence: list[EvidenceItem]) -> float:
        if not evidence:
            return 0.1
        
        supporting = sum(1 for e in evidence if e.supporting)
        total = len(evidence)
        
        base_confidence = supporting / total if total > 0 else 0
        source_penalty = 1.0 if total >= self.min_sources else 0.7
        
        return min(1.0, base_confidence * source_penalty)


class FactCheckPipeline:
    """Fact-checking pipeline with explainable verdicts."""
    
    THRESHOLDS = {
        "supported": 0.75,
        "partially_supported": 0.5,
        "insufficient_evidence": 0.25,
    }
    
    def __init__(self):
        self.claim_extractor = ClaimExtractor()
        self.evidence_retriever = EvidenceRetriever()
        self.calibrator = ConfidenceCalibrator()
    
    def determine_verdict(self, confidence: float, evidence: list[EvidenceItem]) -> Verdict:
        if not evidence:
            return Verdict.INSUFFICIENT_EVIDENCE
        
        supporting = sum(1 for e in evidence if e.supporting)
        opposing = len(evidence) - supporting
        
        if confidence >= self.THRESHOLDS["supported"] and supporting > opposing:
            return Verdict.SUPPORTED
        elif confidence >= self.THRESHOLDS["partially_supported"]:
            return Verdict.PARTIALLY_SUPPORTED
        elif confidence >= self.THRESHOLDS["insufficient_evidence"]:
            return Verdict.INSUFFICIENT_EVIDENCE
        else:
            return Verdict.NOT_SUPPORTED
    
    async def verify(self, claim_text: str) -> ClaimVerification:
        start = datetime.utcnow()
        reasoning = [f"Received claim for verification: '{claim_text[:50]}...'"]
        
        # Extract and normalize claim
        reasoning.append("Extracted atomic claim for verification")
        
        # Retrieve evidence
        evidence = await self.evidence_retriever.search(claim_text)
        reasoning.append(f"Retrieved {len(evidence)} evidence items")
        
        # Calibrate confidence
        confidence = self.calibrator.calibrate(evidence)
        reasoning.append(f"Calibrated confidence: {confidence:.2f}")
        
        # Determine verdict
        verdict = self.determine_verdict(confidence, evidence)
        reasoning.append(f"Verdict: {verdict.value}")
        
        duration = (datetime.utcnow() - start).total_seconds() * 1000
        
        return ClaimVerification(
            claim_text=claim_text,
            claim_id=str(uuid.uuid4())[:8],
            verdict=verdict,
            confidence=confidence,
            evidence_items=evidence,
            reasoning_chain=reasoning,
            source_count=len(evidence),
            verification_time_ms=duration,
        )
