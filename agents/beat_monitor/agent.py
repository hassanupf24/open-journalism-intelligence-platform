"""Beat Monitor Agent."""

from pathlib import Path
import uuid
import yaml
from agents.beat_monitor.pipeline import BeatMonitorPipeline
from agents.beat_monitor.schemas import Monitor, Alert, AlertRule, AlertPriority, RuleType


class BeatMonitorAgent:
    """Beat Monitor Agent - Rule-based alerting on government feeds."""
    
    def __init__(self, config_path: Path = None):
        self.config = self._load_config(config_path)
        self.pipeline = BeatMonitorPipeline()
        self.monitors: dict[str, Monitor] = {}
        self.alerts: list[Alert] = []
    
    def _load_config(self, config_path: Path = None) -> dict:
        if config_path is None:
            config_path = Path(__file__).parent / "config.yaml"
        if config_path.exists():
            with open(config_path) as f:
                return yaml.safe_load(f) or {}
        return {}
    
    async def add_monitor(self, name: str, sources: list[str],
                         keywords: list[str] = None) -> Monitor:
        rules = []
        for kw in (keywords or []):
            rules.append(AlertRule(
                rule_id=str(uuid.uuid4())[:8],
                rule_type=RuleType.KEYWORD,
                pattern=kw,
            ))
        
        monitor = Monitor(
            monitor_id=str(uuid.uuid4())[:8],
            name=name,
            sources=sources,
            rules=rules,
        )
        self.monitors[monitor.monitor_id] = monitor
        return monitor
    
    async def check_updates(self) -> list[Alert]:
        new_alerts = []
        for monitor in self.monitors.values():
            if monitor.active:
                alerts = await self.pipeline.check_monitor(monitor)
                new_alerts.extend(alerts)
                self.alerts.extend(alerts)
        return new_alerts
    
    async def get_alerts(self, priority: AlertPriority = None,
                        unacknowledged_only: bool = False) -> list[Alert]:
        alerts = self.alerts
        if priority:
            alerts = [a for a in alerts if a.priority == priority]
        if unacknowledged_only:
            alerts = [a for a in alerts if not a.acknowledged]
        return alerts
    
    async def acknowledge_alert(self, alert_id: str) -> bool:
        for alert in self.alerts:
            if alert.alert_id == alert_id:
                alert.acknowledged = True
                return True
        return False
