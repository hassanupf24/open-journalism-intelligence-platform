"""
OpenJournalism Intelligence Platform (OJIP) - Core Module

Shared utilities, data models, and infrastructure for all OJIP agents.
"""

__version__ = "0.1.0"
__author__ = "OJIP Contributors"

# Ingestion
from core.ingestion import (
    BaseIngestionClient,
    CrossrefClient,
    OpenAlexClient,
    CourtRecordsClient,
    WebScraper,
)

# NLP
from core.nlp import (
    EntityExtractor,
    EntityResolver,
    OpenEmbeddings,
    TextProcessor,
    ClaimExtractor,
)

# Scoring
from core.scoring import (
    CredibilityScorer,
    RelevanceScorer,
    CompositeScorer,
)

# Explainability
from core.explainability import (
    AuditTrail,
    ExplanationGenerator,
    ReasoningTrace,
)

# Storage
from core.storage import (
    Database,
    DocumentStore,
)

# Security
from core.security import (
    encrypt_data,
    decrypt_data,
    hash_data,
    MetadataStripper,
)

# Utils
from core.utils import (
    load_config,
    Config,
    setup_logging,
)

__all__ = [
    # Version info
    "__version__",
    "__author__",
    # Ingestion
    "BaseIngestionClient",
    "CrossrefClient",
    "OpenAlexClient",
    "CourtRecordsClient",
    "WebScraper",
    # NLP
    "EntityExtractor",
    "EntityResolver",
    "OpenEmbeddings",
    "TextProcessor",
    "ClaimExtractor",
    # Scoring
    "CredibilityScorer",
    "RelevanceScorer",
    "CompositeScorer",
    # Explainability
    "AuditTrail",
    "ExplanationGenerator",
    "ReasoningTrace",
    # Storage
    "Database",
    "DocumentStore",
    # Security
    "encrypt_data",
    "decrypt_data",
    "hash_data",
    "MetadataStripper",
    # Utils
    "load_config",
    "Config",
    "setup_logging",
]
