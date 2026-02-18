# Beat Monitor Agent

**Rule-based alerting on government feeds, court filings, and regulatory changes.**

## Features
- Monitor RSS and open government feeds
- Rule-based change detection
- Entity-specific alerts
- Deterministic trigger conditions
- Alert prioritization

## Usage
```python
from agents.beat_monitor import BeatMonitorAgent

agent = BeatMonitorAgent()
await agent.add_monitor("EPA regulations", sources=["federal_register"])
alerts = await agent.check_updates()
```
