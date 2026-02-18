"""
Claim Extractor

Extract atomic claims from text for fact-checking.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any
import re
from loguru import logger


class ClaimType(Enum):
    """Types of claims."""
    FACTUAL = "factual"  # Verifiable facts
    STATISTICAL = "statistical"  # Numbers, percentages
    QUOTE = "quote"  # Attributed statements
    CAUSAL = "causal"  # Cause-effect claims
    COMPARISON = "comparison"  # X is better/more than Y
    TEMPORAL = "temporal"  # Time-based claims
    PREDICTION = "prediction"  # Future claims
    OPINION = "opinion"  # Subjective statements


class VerifiabilityLevel(Enum):
    """How verifiable a claim is."""
    HIGH = "high"  # Can be verified with public data
    MEDIUM = "medium"  # Partially verifiable
    LOW = "low"  # Hard to verify
    UNVERIFIABLE = "unverifiable"  # Opinion, prediction


@dataclass
class Claim:
    """An extracted claim."""
    claim_id: str
    text: str
    claim_type: ClaimType
    verifiability: VerifiabilityLevel
    source_text: str  # Original text containing claim
    start_position: int
    end_position: int
    entities: list[str]  # Named entities in claim
    temporal_references: list[str]  # Dates, times
    numerical_values: list[dict[str, Any]]  # Numbers in claim
    confidence: float  # Extraction confidence
    metadata: dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "claim_id": self.claim_id,
            "text": self.text,
            "type": self.claim_type.value,
            "verifiability": self.verifiability.value,
            "source_text": self.source_text,
            "entities": self.entities,
            "temporal_references": self.temporal_references,
            "numerical_values": self.numerical_values,
            "confidence": self.confidence,
            "metadata": self.metadata,
        }


@dataclass
class ClaimExtractionResult:
    """Result of claim extraction."""
    claims: list[Claim]
    source_length: int
    processing_time_ms: float
    claim_density: float  # Claims per 100 words


class ClaimExtractor:
    """
    Extract verifiable claims from text.
    
    Uses pattern matching and heuristics to identify
    atomic claims suitable for fact-checking.
    """
    
    # Claim indicator patterns
    FACTUAL_INDICATORS = [
        r'\b(is|are|was|were|has|have|had)\b',
        r'\b(according to|reports|states|shows|found)\b',
        r'\b(increased|decreased|rose|fell|grew|dropped)\b',
    ]
    
    STATISTICAL_INDICATORS = [
        r'\b(\d+(?:\.\d+)?)\s*(%|percent|percentage)\b',
        r'\b(\d+(?:,\d{3})*)\b',
        r'\b(million|billion|trillion|thousand)\b',
    ]
    
    CAUSAL_INDICATORS = [
        r'\b(because|caused|led to|resulted in|due to)\b',
        r'\b(therefore|consequently|as a result)\b',
    ]
    
    COMPARISON_INDICATORS = [
        r'\b(more|less|better|worse|higher|lower|greater|fewer)\b',
        r'\b(compared to|than|versus|vs\.?)\b',
    ]
    
    OPINION_INDICATORS = [
        r'\b(I think|I believe|in my opinion|arguably)\b',
        r'\b(should|must|ought to|need to)\b',
        r'\b(best|worst|greatest|terrible|amazing)\b',
    ]
    
    def __init__(
        self,
        min_claim_length: int = 20,
        max_claim_length: int = 500,
    ):
        """
        Initialize claim extractor.
        
        Args:
            min_claim_length: Minimum characters for a claim
            max_claim_length: Maximum characters for a claim
        """
        self.min_claim_length = min_claim_length
        self.max_claim_length = max_claim_length
        self._claim_counter = 0
    
    def _generate_claim_id(self) -> str:
        """Generate unique claim ID."""
        self._claim_counter += 1
        return f"claim_{self._claim_counter:06d}"
    
    def _classify_claim(self, text: str) -> tuple[ClaimType, float]:
        """
        Classify claim type based on patterns.
        
        Returns:
            Tuple of (ClaimType, confidence)
        """
        text_lower = text.lower()
        
        # Check for opinion indicators first
        for pattern in self.OPINION_INDICATORS:
            if re.search(pattern, text_lower):
                return ClaimType.OPINION, 0.8
        
        # Check for statistical claims
        for pattern in self.STATISTICAL_INDICATORS:
            if re.search(pattern, text_lower):
                return ClaimType.STATISTICAL, 0.9
        
        # Check for quoted claims
        if '"' in text or '"' in text:
            return ClaimType.QUOTE, 0.85
        
        # Check for causal claims
        for pattern in self.CAUSAL_INDICATORS:
            if re.search(pattern, text_lower):
                return ClaimType.CAUSAL, 0.75
        
        # Check for comparisons
        for pattern in self.COMPARISON_INDICATORS:
            if re.search(pattern, text_lower):
                return ClaimType.COMPARISON, 0.7
        
        # Check for temporal claims
        date_pattern = r'\b(january|february|march|april|may|june|july|august|september|october|november|december|\d{4}|yesterday|today|last\s+\w+)\b'
        if re.search(date_pattern, text_lower):
            return ClaimType.TEMPORAL, 0.7
        
        # Default to factual
        return ClaimType.FACTUAL, 0.6
    
    def _assess_verifiability(
        self,
        text: str,
        claim_type: ClaimType,
    ) -> VerifiabilityLevel:
        """
        Assess how verifiable a claim is.
        
        Args:
            text: Claim text
            claim_type: Type of claim
            
        Returns:
            VerifiabilityLevel
        """
        if claim_type == ClaimType.OPINION:
            return VerifiabilityLevel.UNVERIFIABLE
        
        if claim_type == ClaimType.PREDICTION:
            return VerifiabilityLevel.UNVERIFIABLE
        
        text_lower = text.lower()
        
        # High verifiability indicators
        if claim_type == ClaimType.STATISTICAL:
            return VerifiabilityLevel.HIGH
        
        if re.search(r'according to|reported by|found that', text_lower):
            return VerifiabilityLevel.HIGH
        
        if claim_type == ClaimType.QUOTE:
            return VerifiabilityLevel.HIGH
        
        # Medium verifiability
        if claim_type in (ClaimType.CAUSAL, ClaimType.COMPARISON):
            return VerifiabilityLevel.MEDIUM
        
        if claim_type == ClaimType.TEMPORAL:
            return VerifiabilityLevel.MEDIUM
        
        # Check for specific entities (more specific = more verifiable)
        proper_noun_pattern = r'\b[A-Z][a-z]+\b'
        proper_nouns = re.findall(proper_noun_pattern, text)
        
        if len(proper_nouns) >= 2:
            return VerifiabilityLevel.HIGH
        elif len(proper_nouns) >= 1:
            return VerifiabilityLevel.MEDIUM
        
        return VerifiabilityLevel.LOW
    
    def _extract_entities(self, text: str) -> list[str]:
        """Extract named entities from claim text."""
        # Simple proper noun extraction
        pattern = r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b'
        matches = re.findall(pattern, text)
        
        # Filter common words
        common = {'The', 'This', 'That', 'These', 'Those', 'And', 'But', 'Or'}
        return [m for m in matches if m not in common]
    
    def _extract_temporal(self, text: str) -> list[str]:
        """Extract temporal references from claim."""
        patterns = [
            r'\b\d{4}\b',  # Years
            r'\b(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{1,2}(?:,?\s+\d{4})?\b',
            r'\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b',
            r'\b(?:yesterday|today|tomorrow|last\s+\w+|next\s+\w+)\b',
        ]
        
        temporal = []
        text_lower = text.lower()
        
        for pattern in patterns:
            matches = re.findall(pattern, text_lower)
            temporal.extend(matches)
        
        return list(set(temporal))
    
    def _extract_numbers(self, text: str) -> list[dict[str, Any]]:
        """Extract numerical values from claim."""
        pattern = r'(?:[$€£]?\s*)?(\d{1,3}(?:,\d{3})*(?:\.\d+)?|\d+(?:\.\d+)?)\s*(%|percent|million|billion|thousand)?'
        
        numbers = []
        for match in re.finditer(pattern, text, re.IGNORECASE):
            num_str = match.group(1).replace(',', '')
            modifier = match.group(2)
            
            try:
                value = float(num_str)
                numbers.append({
                    'value': value,
                    'original': match.group(0).strip(),
                    'modifier': modifier,
                })
            except ValueError:
                continue
        
        return numbers
    
    def _split_into_claims(self, text: str) -> list[tuple[str, int, int]]:
        """
        Split text into potential claim sentences.
        
        Returns:
            List of (claim_text, start_pos, end_pos)
        """
        # Split on sentence boundaries
        sentence_pattern = r'(?<=[.!?])\s+'
        
        claims = []
        current_pos = 0
        
        parts = re.split(sentence_pattern, text)
        
        for part in parts:
            part = part.strip()
            if not part:
                continue
            
            # Find actual position in text
            start_pos = text.find(part, current_pos)
            if start_pos == -1:
                start_pos = current_pos
            end_pos = start_pos + len(part)
            current_pos = end_pos
            
            # Check length requirements
            if self.min_claim_length <= len(part) <= self.max_claim_length:
                claims.append((part, start_pos, end_pos))
        
        return claims
    
    def extract(self, text: str) -> ClaimExtractionResult:
        """
        Extract claims from text.
        
        Args:
            text: Source text
            
        Returns:
            ClaimExtractionResult with extracted claims
        """
        start_time = datetime.utcnow()
        
        potential_claims = self._split_into_claims(text)
        
        claims = []
        for claim_text, start_pos, end_pos in potential_claims:
            # Classify claim type
            claim_type, confidence = self._classify_claim(claim_text)
            
            # Assess verifiability
            verifiability = self._assess_verifiability(claim_text, claim_type)
            
            # Extract entities and values
            entities = self._extract_entities(claim_text)
            temporal = self._extract_temporal(claim_text)
            numbers = self._extract_numbers(claim_text)
            
            claim = Claim(
                claim_id=self._generate_claim_id(),
                text=claim_text,
                claim_type=claim_type,
                verifiability=verifiability,
                source_text=text,
                start_position=start_pos,
                end_position=end_pos,
                entities=entities,
                temporal_references=temporal,
                numerical_values=numbers,
                confidence=confidence,
            )
            claims.append(claim)
        
        processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        # Calculate claim density
        word_count = len(text.split())
        claim_density = (len(claims) / word_count * 100) if word_count > 0 else 0
        
        return ClaimExtractionResult(
            claims=claims,
            source_length=len(text),
            processing_time_ms=processing_time,
            claim_density=claim_density,
        )
    
    def extract_verifiable(
        self,
        text: str,
        min_verifiability: VerifiabilityLevel = VerifiabilityLevel.MEDIUM,
    ) -> list[Claim]:
        """
        Extract only verifiable claims.
        
        Args:
            text: Source text
            min_verifiability: Minimum verifiability level
            
        Returns:
            List of verifiable claims
        """
        result = self.extract(text)
        
        verifiability_order = [
            VerifiabilityLevel.UNVERIFIABLE,
            VerifiabilityLevel.LOW,
            VerifiabilityLevel.MEDIUM,
            VerifiabilityLevel.HIGH,
        ]
        
        min_index = verifiability_order.index(min_verifiability)
        
        return [
            c for c in result.claims
            if verifiability_order.index(c.verifiability) >= min_index
        ]
