"""Fact-Check Sentinel Tests."""
import pytest
from agents.fact_check_sentinel.schemas import ClaimVerification, Verdict, EvidenceItem
from agents.fact_check_sentinel.pipeline import ConfidenceCalibrator


class TestConfidenceCalibrator:
    def test_no_evidence(self):
        calibrator = ConfidenceCalibrator()
        assert calibrator.calibrate([]) == 0.1
    
    def test_all_supporting(self):
        calibrator = ConfidenceCalibrator(min_sources=2)
        evidence = [
            EvidenceItem("Source1", "http://a.com", "academic", 0.8, True, "text"),
            EvidenceItem("Source2", "http://b.com", "academic", 0.7, True, "text"),
        ]
        confidence = calibrator.calibrate(evidence)
        assert confidence == 1.0
