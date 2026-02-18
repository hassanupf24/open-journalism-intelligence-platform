"""Beat Monitor Pipeline."""

from datetime import datetime
import re
import uuid
from agents.beat_monitor.schemas import Monitor, Alert, AlertRule, AlertPriority, RuleType


class RuleEngine:
    """Deterministic rule evaluation engine."""
    
    def evaluate(self, rule: AlertRule, text: str, metadata: dict = None) -> bool:
        if not rule.enabled:
            return False
        
        text_lower = text.lower()
        
        if rule.rule_type == RuleType.KEYWORD:
            return rule.pattern.lower() in text_lower
        elif rule.rule_type == RuleType.REGEX:
            return bool(re.search(rule.pattern, text, re.IGNORECASE))
        elif rule.rule_type == RuleType.ENTITY:
            return rule.pattern.lower() in text_lower
        elif rule.rule_type == RuleType.DOCUMENT_TYPE:
            doc_type = (metadata or {}).get("document_type", "")
            return rule.pattern.lower() == doc_type.lower()
        return False


class FeedFetcher:
    """Fetch updates from configured sources."""
    
    async def fetch(self, source: str, since: datetime = None) -> list[dict]:
        # Placeholder - would connect to RSS, APIs
        return []


class BeatMonitorPipeline:
    """Beat monitoring pipeline."""
    
    def __init__(self):
        self.rule_engine = RuleEngine()
        self.fetcher = FeedFetcher()
    
    async def check_monitor(self, monitor: Monitor) -> list[Alert]:
        alerts = []
        
        for source in monitor.sources:
            items = await self.fetcher.fetch(source, monitor.last_checked)
            
            for item in items:
                text = f"{item.get('title', '')} {item.get('summary', '')}"
                matched_rules = []
                max_priority = AlertPriority.LOW
                
                for rule in monitor.rules:
                    if self.rule_engine.evaluate(rule, text, item):
                        matched_rules.append(rule.rule_id)
                        if rule.priority.value < max_priority.value:
                            max_priority = rule.priority
                
                if matched_rules:
                    alert = Alert(
                        alert_id=str(uuid.uuid4())[:8],
                        monitor_id=monitor.monitor_id,
                        priority=max_priority,
                        title=item.get("title", "Untitled"),
                        summary=item.get("summary", "")[:500],
                        source_url=item.get("url", ""),
                        matched_rules=matched_rules,
                        document_type=item.get("document_type", "unknown"),
                        published_at=item.get("published", datetime.utcnow()),
                    )
                    alerts.append(alert)
        
        monitor.last_checked = datetime.utcnow()
        return alerts
