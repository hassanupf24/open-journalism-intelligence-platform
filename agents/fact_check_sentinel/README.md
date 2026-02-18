# Fact-Check Sentinel Agent

**Verify claims with retrieval-augmented evidence linking and confidence calibration.**

## Features
- Extract claims from text
- Cross-reference with authoritative sources
- Semantic similarity matching
- Transparent confidence scoring
- Evidence chain documentation

## Usage
```python
from agents.fact_check_sentinel import FactCheckSentinelAgent

agent = FactCheckSentinelAgent()
result = await agent.verify_claim("The Arctic ice cap has decreased by 40% since 1979")
print(f"Verdict: {result.verdict}")
print(result.get_explanation())
```
