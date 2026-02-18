"""Beat Monitor Explainability."""
from core.explainability import Explanation
from agents.beat_monitor.schemas import Alert

class BeatMonitorExplainer:
    def explain_alert(self, alert: Alert) -> Explanation:
        return Explanation(
            title=f"Alert: {alert.title}",
            summary=f"Priority: {alert.priority.value}, matched {len(alert.matched_rules)} rules",
            reasoning_steps=[
                f"Document detected from source",
                f"Matched rules: {', '.join(alert.matched_rules)}",
                f"Assigned priority: {alert.priority.value}",
            ],
            evidence_links=[alert.source_url] if alert.source_url else [],
            confidence=1.0,
            uncertainty_factors=[],
        )
