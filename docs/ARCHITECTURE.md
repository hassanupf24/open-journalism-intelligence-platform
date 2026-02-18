# OJIP Architecture

This document describes the architecture of the OpenJournalism Intelligence Platform.

## Overview

OJIP is a modular, Python-first AI agent suite designed for investigative journalism. The architecture prioritizes:

1. **Transparency** - All scores are decomposable with feature-level explanations
2. **Auditability** - Complete audit trails with hash chain integrity
3. **Open Source** - No proprietary APIs or black-box models
4. **Modularity** - Each agent is self-contained and independently deployable

## Directory Structure

```
open-journalism-intelligence-platform/
├── core/                    # Shared infrastructure
│   ├── ingestion/          # Data ingestion clients
│   ├── nlp/                # NLP utilities
│   ├── scoring/            # Transparent scoring systems
│   ├── explainability/     # Audit trails and explanations
│   ├── storage/            # Data persistence
│   ├── security/           # Encryption and source protection
│   └── utils/              # Configuration and logging
├── agents/                  # Individual agents
│   ├── source_scout/       # Expert source discovery
│   ├── foia_assistant/     # FOIA request management
│   ├── fact_check_sentinel/# Claim verification
│   └── ...                 # 12 more agents
├── tests/                   # Test suite
├── docs/                    # Documentation
└── docker/                  # Container configurations
```

## Core Modules

### Ingestion Layer

All data comes from open, verifiable sources:
- **Crossref** - Scholarly publication metadata
- **OpenAlex** - Academic entities and citations
- **CourtListener** - Legal records and opinions
- **Web Scraper** - Generic web content with robots.txt compliance

### NLP Pipeline

Built on open-source tools:
- **spaCy** - Entity extraction and NER
- **sentence-transformers** - Semantic embeddings
- **Custom extractors** - Claim identification and classification

### Scoring System

All scores use transparent, additive models:
- **CredibilityScorer** - Source credibility with feature breakdown
- **RelevanceScorer** - Topical relevance with explanation
- **CompositeScorer** - Weighted combination of multiple scores

### Explainability

Every output includes:
- Feature-level contributions
- Evidence links
- Uncertainty indicators
- Complete audit trail

## Agent Architecture

Each agent follows the same structure:

```
agent_name/
├── __init__.py      # Module exports
├── agent.py         # Main agent class
├── pipeline.py      # Processing pipeline
├── schemas.py       # Data models
├── explain.py       # Explainability helpers
├── config.yaml      # Configuration
├── README.md        # Documentation
└── tests/           # Unit tests
```

## Data Flow

```
[Open Data Sources]
        ↓
[Ingestion Clients] ← Rate limiting, provenance tracking
        ↓
[NLP Processing] ← Entity extraction, claim identification
        ↓
[Scoring] ← Transparent, decomposable scores
        ↓
[Explainability] ← Audit trail, explanations
        ↓
[Output] ← JSON with evidence links and uncertainty
```

## Security

- **Encryption** - Fernet symmetric encryption for sensitive data
- **Metadata Stripping** - Remove identifying information from documents
- **Audit Logging** - Hash chain integrity for tamper detection
