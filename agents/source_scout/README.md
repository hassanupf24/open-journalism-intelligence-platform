# Source Scout Agent

**Proactively discover, vet, and rank credible human sources for journalists using open data only.**

## Purpose

The Source Scout Agent helps investigative journalists find credible expert sources by:
- Searching open academic databases (Crossref, OpenAlex)
- Analyzing publication history and citation networks
- Scoring expertise and credibility transparently
- Providing fully explained rankings

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Source Scout Agent                       │
├─────────────────────────────────────────────────────────────┤
│  1. Data Ingestion Layer                                    │
│     ├── Crossref API (publications, citations)              │
│     ├── OpenAlex API (authors, institutions)                │
│     └── Public directories                                  │
├─────────────────────────────────────────────────────────────┤
│  2. Entity Extraction & Normalization                       │
│     ├── Name normalization                                  │
│     ├── Institution resolution                              │
│     └── ORCID linking                                       │
├─────────────────────────────────────────────────────────────┤
│  3. Entity Resolution                                       │
│     └── Cross-source identity matching                      │
├─────────────────────────────────────────────────────────────┤
│  4. Credibility Scoring (Transparent)                       │
│     ├── Publication history score                           │
│     ├── Citation network score                              │
│     └── Institutional affiliation score                     │
├─────────────────────────────────────────────────────────────┤
│  5. Topical Relevance Modeling                              │
│     ├── Keyword matching                                    │
│     ├── Semantic similarity                                 │
│     └── Topic modeling alignment                            │
├─────────────────────────────────────────────────────────────┤
│  6. Explainability Layer                                    │
│     ├── Score decomposition                                 │
│     ├── Evidence links                                      │
│     └── Uncertainty indicators                              │
└─────────────────────────────────────────────────────────────┘
```

## Usage

```python
from agents.source_scout import SourceScoutAgent

# Initialize agent
agent = SourceScoutAgent()

# Discover sources on a topic
results = await agent.discover_sources(
    topic="climate change policy",
    expertise_domains=["environmental science", "public policy"],
    max_results=20,
)

# Each result includes full explanation
for source in results:
    print(f"Name: {source.name}")
    print(f"Score: {source.credibility_score:.2f}")
    print(source.get_explanation())
```

## Output Format

Each source includes:
- **Credibility score breakdown** - Feature-by-feature contributions
- **Topical relevance** - Why this source matches the query
- **Evidence links** - URLs to verify all claims
- **Uncertainty flags** - Known limitations in the data

## Scoring Methodology

All scores use **linear, additive models** with transparent weights:

| Feature | Weight | Description |
|---------|--------|-------------|
| Publication count | 0.15 | Number of relevant publications |
| H-index | 0.20 | Citation impact metric |
| Domain expertise | 0.15 | Topic-specific publication history |
| Citation growth | 0.10 | Recent citation trajectory |
| Institution rank | 0.10 | Affiliation quality |
| Affiliation stability | 0.05 | Career stability indicator |
