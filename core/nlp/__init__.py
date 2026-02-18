"""
NLP Module

Natural language processing utilities for text analysis.
"""

from core.nlp.entity_extraction import EntityExtractor, Entity
from core.nlp.embeddings import EmbeddingProvider, OpenEmbeddings
from core.nlp.text_processor import TextProcessor
from core.nlp.claim_extractor import ClaimExtractor, Claim

__all__ = [
    "EntityExtractor",
    "Entity",
    "EmbeddingProvider",
    "OpenEmbeddings",
    "TextProcessor",
    "ClaimExtractor",
    "Claim",
]
