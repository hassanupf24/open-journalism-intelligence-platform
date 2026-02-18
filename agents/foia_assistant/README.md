# FOIA Assistant Agent

**Manage FOIA requests end-to-end with template-driven drafting and lifecycle tracking.**

## Purpose
- Identify appropriate jurisdictions and agencies
- Draft FOIA requests using templates
- Track request lifecycle with state machines
- Automate follow-ups and deadline management
- Ingest and summarize released documents

## Usage
```python
from agents.foia_assistant import FOIAAssistantAgent

agent = FOIAAssistantAgent()
request = await agent.create_request(
    subject="Police use of force data",
    agency="City Police Department",
    jurisdiction="city",
)
print(request.draft_letter)
```
