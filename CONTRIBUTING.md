# Contributing to OJIP

Thank you for your interest in contributing to the OpenJournalism Intelligence Platform!

## Development Setup

1. **Clone the repository**
```bash
git clone https://github.com/your-org/open-journalism-intelligence-platform.git
cd open-journalism-intelligence-platform
```

2. **Create a virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
pip install -e .
```

4. **Download NLP models**
```bash
python -m spacy download en_core_web_sm
```

5. **Run tests**
```bash
pytest tests/ -v
```

## Code Style

- **Python 3.10+** - Use type hints throughout
- **Black** - Code formatting
- **isort** - Import sorting
- **Ruff** - Linting

Run formatters:
```bash
black .
isort .
ruff check .
```

## Architecture Guidelines

### Adding a New Agent

1. Create agent directory: `agents/your_agent/`
2. Add required files:
   - `__init__.py` - Module exports
   - `agent.py` - Main agent class
   - `schemas.py` - Data models
   - `pipeline.py` - Processing logic
   - `config.yaml` - Configuration
   - `README.md` - Documentation
   - `tests/` - Unit tests

3. Follow existing agents as templates

### Core Principles

1. **Open Source Only** - No proprietary APIs or libraries
2. **Transparent Scoring** - All scores must be decomposable
3. **Full Provenance** - Track source of all data
4. **Audit Trails** - Log all operations

### Data Classes

Use `@dataclass` for all data models:
```python
from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class MyResult:
    id: str
    score: float
    evidence: list[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
```

## Testing

- Write tests in `agents/your_agent/tests/` or `tests/`
- Use pytest fixtures for common setup
- Aim for >80% coverage on new code

## Pull Requests

1. Create a feature branch
2. Make your changes
3. Run tests and linters
4. Submit PR with clear description

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
