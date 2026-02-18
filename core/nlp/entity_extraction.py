"""
Entity Extraction

Extract named entities from text using open-source NLP.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any
import spacy
from loguru import logger


class EntityType(Enum):
    """Types of named entities."""
    PERSON = "PERSON"
    ORGANIZATION = "ORG"
    LOCATION = "GPE"
    DATE = "DATE"
    MONEY = "MONEY"
    PERCENT = "PERCENT"
    TIME = "TIME"
    FACILITY = "FAC"
    PRODUCT = "PRODUCT"
    EVENT = "EVENT"
    LAW = "LAW"
    NORP = "NORP"  # Nationalities, religious, political groups
    WORK_OF_ART = "WORK_OF_ART"
    LANGUAGE = "LANGUAGE"
    QUANTITY = "QUANTITY"
    ORDINAL = "ORDINAL"
    CARDINAL = "CARDINAL"


@dataclass
class Entity:
    """An extracted named entity."""
    text: str
    entity_type: EntityType
    start_char: int
    end_char: int
    confidence: float
    context: str  # Surrounding text
    normalized_text: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "text": self.text,
            "type": self.entity_type.value,
            "start": self.start_char,
            "end": self.end_char,
            "confidence": self.confidence,
            "context": self.context,
            "normalized": self.normalized_text,
            "metadata": self.metadata,
        }


@dataclass
class EntityExtractionResult:
    """Result of entity extraction."""
    entities: list[Entity]
    text_length: int
    processing_time_ms: float
    model_used: str
    warnings: list[str] = field(default_factory=list)


class EntityExtractor:
    """
    Extract named entities using spaCy.
    
    Uses open-source spaCy models for NER.
    """
    
    def __init__(
        self,
        model_name: str = "en_core_web_sm",
        context_window: int = 50,
    ):
        """
        Initialize entity extractor.
        
        Args:
            model_name: spaCy model name
            context_window: Characters of context around entities
        """
        self.model_name = model_name
        self.context_window = context_window
        self._nlp = None
    
    def _load_model(self) -> None:
        """Lazy load spaCy model."""
        if self._nlp is None:
            try:
                self._nlp = spacy.load(self.model_name)
                logger.info(f"Loaded spaCy model: {self.model_name}")
            except OSError:
                # Try to download the model
                logger.warning(f"Model {self.model_name} not found, using blank model")
                self._nlp = spacy.blank("en")
    
    def _get_context(self, text: str, start: int, end: int) -> str:
        """Get context around an entity."""
        context_start = max(0, start - self.context_window)
        context_end = min(len(text), end + self.context_window)
        return text[context_start:context_end]
    
    def extract(
        self,
        text: str,
        entity_types: list[EntityType] | None = None,
    ) -> EntityExtractionResult:
        """
        Extract named entities from text.
        
        Args:
            text: Text to process
            entity_types: Filter to specific entity types
            
        Returns:
            EntityExtractionResult with extracted entities
        """
        self._load_model()
        
        start_time = datetime.utcnow()
        
        doc = self._nlp(text)
        
        entities = []
        warnings = []
        
        for ent in doc.ents:
            # Map spaCy label to EntityType
            try:
                entity_type = EntityType(ent.label_)
            except ValueError:
                # Unknown entity type
                warnings.append(f"Unknown entity type: {ent.label_}")
                continue
            
            # Filter by type if specified
            if entity_types and entity_type not in entity_types:
                continue
            
            # Calculate confidence (spaCy doesn't provide this directly)
            # Use a heuristic based on entity length and context
            confidence = min(0.95, 0.5 + len(ent.text.split()) * 0.1)
            
            entity = Entity(
                text=ent.text,
                entity_type=entity_type,
                start_char=ent.start_char,
                end_char=ent.end_char,
                confidence=confidence,
                context=self._get_context(text, ent.start_char, ent.end_char),
                normalized_text=ent.text.lower().strip(),
            )
            entities.append(entity)
        
        processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        return EntityExtractionResult(
            entities=entities,
            text_length=len(text),
            processing_time_ms=processing_time,
            model_used=self.model_name,
            warnings=warnings,
        )
    
    def extract_batch(
        self,
        texts: list[str],
        entity_types: list[EntityType] | None = None,
    ) -> list[EntityExtractionResult]:
        """
        Extract entities from multiple texts.
        
        Args:
            texts: List of texts
            entity_types: Filter to specific entity types
            
        Returns:
            List of EntityExtractionResult objects
        """
        self._load_model()
        
        results = []
        
        for doc in self._nlp.pipe(texts):
            start_time = datetime.utcnow()
            text = doc.text
            
            entities = []
            for ent in doc.ents:
                try:
                    entity_type = EntityType(ent.label_)
                except ValueError:
                    continue
                
                if entity_types and entity_type not in entity_types:
                    continue
                
                confidence = min(0.95, 0.5 + len(ent.text.split()) * 0.1)
                
                entity = Entity(
                    text=ent.text,
                    entity_type=entity_type,
                    start_char=ent.start_char,
                    end_char=ent.end_char,
                    confidence=confidence,
                    context=self._get_context(text, ent.start_char, ent.end_char),
                    normalized_text=ent.text.lower().strip(),
                )
                entities.append(entity)
            
            processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            results.append(EntityExtractionResult(
                entities=entities,
                text_length=len(text),
                processing_time_ms=processing_time,
                model_used=self.model_name,
            ))
        
        return results
    
    def find_persons(self, text: str) -> list[Entity]:
        """Extract person entities."""
        result = self.extract(text, [EntityType.PERSON])
        return result.entities
    
    def find_organizations(self, text: str) -> list[Entity]:
        """Extract organization entities."""
        result = self.extract(text, [EntityType.ORGANIZATION])
        return result.entities
    
    def find_locations(self, text: str) -> list[Entity]:
        """Extract location entities."""
        result = self.extract(text, [EntityType.LOCATION])
        return result.entities
    
    def find_money(self, text: str) -> list[Entity]:
        """Extract money/financial entities."""
        result = self.extract(text, [EntityType.MONEY])
        return result.entities


class EntityResolver:
    """
    Resolve and deduplicate entities across sources.
    
    Uses string similarity and context matching.
    """
    
    def __init__(self, similarity_threshold: float = 0.85):
        """
        Initialize entity resolver.
        
        Args:
            similarity_threshold: Minimum similarity for match
        """
        self.similarity_threshold = similarity_threshold
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate string similarity using Jaccard coefficient."""
        set1 = set(text1.lower().split())
        set2 = set(text2.lower().split())
        
        if not set1 or not set2:
            return 0.0
        
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        return intersection / union if union > 0 else 0.0
    
    def resolve(
        self,
        entities: list[Entity],
    ) -> dict[str, list[Entity]]:
        """
        Group entities that likely refer to the same real-world entity.
        
        Args:
            entities: List of entities to resolve
            
        Returns:
            Dictionary mapping canonical name to entity variants
        """
        # Group by type first
        by_type: dict[EntityType, list[Entity]] = {}
        for entity in entities:
            by_type.setdefault(entity.entity_type, []).append(entity)
        
        resolved: dict[str, list[Entity]] = {}
        
        for entity_type, type_entities in by_type.items():
            # Sort by text length (prefer longer, more specific names)
            sorted_entities = sorted(
                type_entities,
                key=lambda e: len(e.text),
                reverse=True,
            )
            
            for entity in sorted_entities:
                matched = False
                
                for canonical, variants in resolved.items():
                    # Check if this entity matches any existing group
                    for variant in variants:
                        if variant.entity_type != entity.entity_type:
                            continue
                        
                        similarity = self._calculate_similarity(
                            entity.normalized_text or entity.text,
                            variant.normalized_text or variant.text,
                        )
                        
                        if similarity >= self.similarity_threshold:
                            variants.append(entity)
                            matched = True
                            break
                    
                    if matched:
                        break
                
                if not matched:
                    # Create new group
                    resolved[entity.normalized_text or entity.text] = [entity]
        
        return resolved
