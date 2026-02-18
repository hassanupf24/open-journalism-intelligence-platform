"""Fact-Check Sentinel Agent."""

from pathlib import Path
import yaml
from agents.fact_check_sentinel.pipeline import FactCheckPipeline
from agents.fact_check_sentinel.schemas import ClaimVerification, FactCheckRequest
from core.nlp import ClaimExtractor


class FactCheckSentinelAgent:
    """Fact-Check Sentinel - Verify claims with transparent evidence."""
    
    def __init__(self, config_path: Path = None):
        self.config = self._load_config(config_path)
        self.pipeline = FactCheckPipeline()
        self.claim_extractor = ClaimExtractor()
    
    def _load_config(self, config_path: Path = None) -> dict:
        if config_path is None:
            config_path = Path(__file__).parent / "config.yaml"
        if config_path.exists():
            with open(config_path) as f:
                return yaml.safe_load(f) or {}
        return {}
    
    async def verify_claim(self, claim_text: str) -> ClaimVerification:
        """Verify a single claim."""
        return await self.pipeline.verify(claim_text)
    
    async def verify_text(self, text: str) -> list[ClaimVerification]:
        """Extract and verify all claims in text."""
        result = self.claim_extractor.extract(text)
        verifications = []
        for claim in result.claims:
            if claim.is_verifiable:
                verification = await self.verify_claim(claim.text)
                verifications.append(verification)
        return verifications
    
    async def batch_verify(self, claims: list[str]) -> list[ClaimVerification]:
        """Verify multiple claims."""
        return [await self.verify_claim(c) for c in claims]
