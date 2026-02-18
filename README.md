# OpenJournalism Intelligence Platform (OJIP)

> **Open-source AI agents for investigative journalism — transparent, auditable, and built on public data.**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Open Source](https://img.shields.io/badge/Open%20Source-100%25-green.svg)](https://github.com/)

---

## 🎯 Mission

OJIP provides investigative journalists with AI-powered tools that are:

- **🔍 Transparent** — Every decision includes an explanation, reasoning trace, and audit trail
- **📊 Data-Driven** — Built on open public datasets (OpenAlex, Crossref, CourtListener, Census)
- **🔒 Secure** — End-to-end encryption, metadata stripping, and source protection
- **🧱 Modular** — 15 independent agents that work alone or together
- **📖 Open Source** — No proprietary APIs. No black boxes. Everything auditable.

---

## 🤖 Agents (15 Fully Implemented)

### Core Investigation Agents
| Agent | Description | Status |
|-------|-------------|--------|
| **Source Scout** | Discover and rank expert sources using OpenAlex/Crossref | ✅ Complete |
| **Fact-Check Sentinel** | Verify claims against academic literature and public records | ✅ Complete |
| **Document Whisperer** | Extract entities, detect anomalies, and cross-reference documents | ✅ Complete |
| **Money Trail** | Trace financial connections, ownership chains, and corporate networks | ✅ Complete |
| **FOIA Assistant** | Generate and track Freedom of Information requests | ✅ Complete |

### Monitoring & Tracking Agents
| Agent | Description | Status |
|-------|-------------|--------|
| **Beat Monitor** | Rule-based alerts for topics, entities, and document types | ✅ Complete |
| **Misinformation Tracker** | Track narrative mutations, spread velocity, and claim clustering | ✅ Complete |
| **Legal Radar** | Monitor court dockets, filings, and detect legal trends | ✅ Complete |
| **Impact Tracker** | Measure real-world story impact (policy changes, resignations, etc.) | ✅ Complete |

### Content & Preparation Agents
| Agent | Description | Status |
|-------|-------------|--------|
| **Interview Intelligence** | Prepare briefs with timeline reconstruction and contradiction detection | ✅ Complete |
| **Ethics & Bias Auditor** | Audit content for loaded language, sourcing gaps, and perspective imbalance | ✅ Complete |
| **Story Angle Generator** | Generate fresh story angles with key questions and source suggestions | ✅ Complete |
| **Local News Gap Finder** | Identify underreported areas using public data indicators | ✅ Complete |

### Infrastructure Agents
| Agent | Description | Status |
|-------|-------------|--------|
| **Context Memory** | Persistent knowledge graph for cross-investigation context | ✅ Complete |
| **Whistleblower Intake** | Secure, encrypted tip submission with metadata stripping | ✅ Complete |

---

## 📐 Architecture

```
open-journalism-intelligence-platform/
├── agents/                      # 15 AI agents
│   ├── source_scout/           # Each agent contains:
│   │   ├── agent.py            #   - Core agent logic
│   │   ├── pipeline.py         #   - Data processing pipeline
│   │   ├── schemas.py          #   - Pydantic/dataclass models
│   │   ├── explain.py          #   - Explainability module
│   │   ├── config.yaml         #   - Agent configuration
│   │   ├── __init__.py         #   - Public API exports
│   │   └── tests/              #   - Unit tests
│   ├── fact_check_sentinel/
│   ├── document_whisperer/
│   ├── money_trail/
│   ├── misinformation_tracker/
│   ├── whistleblower_intake/
│   ├── ethics_bias_auditor/
│   ├── interview_intelligence/
│   ├── legal_radar/
│   ├── local_news_gap_finder/
│   ├── story_angle_generator/
│   ├── context_memory/
│   ├── impact_tracker/
│   ├── foia_assistant/
│   └── beat_monitor/
├── core/                       # Shared infrastructure
│   ├── ingestion/              # Data source clients (OpenAlex, Crossref, CourtListener)
│   ├── nlp/                    # NLP pipeline (entity extraction, embeddings, claims)
│   ├── scoring/                # Credibility & relevance scoring
│   ├── explainability/         # Audit trail, reasoning trace, explanations
│   ├── storage/                # Database & document store
│   ├── security/               # Encryption, hashing, metadata stripping
│   └── utils/                  # Shared utilities
├── api/                        # FastAPI REST API
│   ├── main.py                 # Application entry point
│   └── routes.py               # All endpoint definitions
├── tests/                      # Integration & system tests
├── config/                     # Global configuration
├── docker/                     # Docker setup
├── requirements.txt            # Dependencies
└── pyproject.toml              # Project configuration
```

---

## 🔧 Each Agent Has

Every agent in OJIP follows the same structure:

| Component | Purpose |
|-----------|---------|
| `agent.py` | Core agent logic and public API methods |
| `pipeline.py` | Multi-step data processing pipeline |
| `schemas.py` | Data models (Pydantic/dataclasses) |
| `explain.py` | Human-readable explanations for all outputs |
| `config.yaml` | Configurable parameters |
| `tests/` | Unit tests for schemas and pipeline components |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/your-repo/open-journalism-intelligence-platform.git
cd open-journalism-intelligence-platform

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or: venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Download NLP models
python -m spacy download en_core_web_sm
```

### Running the API

```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

Then visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

### Running Tests

```bash
# Run all tests
pytest tests/ agents/ -v

# Run specific agent tests
pytest agents/source_scout/tests/ -v
pytest agents/ethics_bias_auditor/tests/ -v

# Run integration tests
pytest tests/test_integration.py -v
```

---

## 📡 API Endpoints

All endpoints are under `/api/v1/`:

| Method | Endpoint | Agent | Description |
|--------|----------|-------|-------------|
| `POST` | `/api/v1/source-scout/search` | Source Scout | Search for expert sources |
| `POST` | `/api/v1/fact-check/verify` | Fact Check | Verify a claim |
| `POST` | `/api/v1/documents/analyze` | Document Whisperer | Analyze a document |
| `POST` | `/api/v1/money-trail/investigate` | Money Trail | Investigate entity ownership |
| `POST` | `/api/v1/misinformation/track` | Misinfo Tracker | Track a claim |
| `POST` | `/api/v1/ethics-audit/audit` | Ethics Auditor | Audit text for bias |
| `POST` | `/api/v1/interview/prepare` | Interview Intel | Prepare interview brief |
| `POST` | `/api/v1/legal/search` | Legal Radar | Search court cases |
| `POST` | `/api/v1/gap-finder/analyze` | Gap Finder | Analyze regional coverage |
| `POST` | `/api/v1/story-angles/generate` | Story Angles | Generate story angles |
| `POST` | `/api/v1/context/investigations` | Context Memory | Create investigation |
| `POST` | `/api/v1/impact/stories` | Impact Tracker | Register story for tracking |
| `POST` | `/api/v1/whistleblower/submit` | Whistleblower | Submit secure tip |
| `GET`  | `/health` | System | Health check |

---

## 🔒 Security & Privacy

- **Encryption**: AES-256 encryption for sensitive data (Fernet-based)
- **Metadata Stripping**: Removes identifying information from documents and submissions
- **Hash Integrity**: SHA-256 content hashing for tamper detection
- **Audit Trails**: Immutable, hash-chained logs of all operations
- **Source Protection**: Whistleblower submissions are sanitized and encrypted at rest
- **No Tracking**: No telemetry, no analytics, no external callbacks

---

## 🧪 Explainability

Every agent output includes:

1. **Reasoning Steps** — Step-by-step explanation of how the result was produced
2. **Confidence Score** — How confident the agent is in its output
3. **Uncertainty Factors** — Known limitations and potential issues
4. **Evidence Links** — Links to source data used in the analysis
5. **Audit Trail** — Hash-chained log of all operations performed

Example:
```python
from agents.ethics_bias_auditor.pipeline import EthicsBiasAuditorPipeline
from agents.ethics_bias_auditor.explain import EthicsBiasAuditorExplainer

pipeline = EthicsBiasAuditorPipeline()
result = await pipeline.audit_text("Your article text here...")

explainer = EthicsBiasAuditorExplainer()
explanation = explainer.explain_audit(result)

print(explanation.summary)
# "Score: 0.68/1.00 with 3 issue(s)"

for step in explanation.reasoning_steps:
    print(f"  {step}")
```

---

## 📦 Dependencies

All open-source. No proprietary APIs.

| Category | Libraries |
|----------|-----------|
| **Core** | pydantic, fastapi, uvicorn, loguru |
| **NLP** | spacy, nltk, transformers, sentence-transformers |
| **Data** | pandas, numpy, networkx |
| **Security** | cryptography |
| **Storage** | sqlalchemy, alembic |
| **HTTP** | httpx, beautifulsoup4 |
| **Testing** | pytest, pytest-asyncio |

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-agent`)
3. Follow the agent structure pattern (agent.py, pipeline.py, schemas.py, explain.py, config.yaml)
4. Add unit tests in `tests/` directory
5. Ensure all tests pass (`pytest -v`)
6. Submit a pull request

---

## 📄 License

MIT License — Free for any use, including commercial.

---

## 🏗️ Design Principles

1. **Transparency Over Accuracy** — We prefer explainable 80% accuracy over black-box 95%
2. **Open Data Only** — All data sources are publicly accessible
3. **Journalist-First** — Tools augment human judgment, never replace it
4. **Modular Architecture** — Each agent is independently useful
5. **Security by Default** — Encryption, sanitization, and audit trails everywhere
