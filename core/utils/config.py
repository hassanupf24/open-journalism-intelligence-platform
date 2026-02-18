"""Configuration management."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
import yaml


@dataclass
class Config:
    """Agent configuration."""
    agent_name: str
    version: str = "1.0.0"
    log_level: str = "INFO"
    data_sources: list[str] = field(default_factory=list)
    scoring_weights: dict[str, float] = field(default_factory=dict)
    rate_limits: dict[str, float] = field(default_factory=dict)
    storage_path: str = "./data"
    extra: dict[str, Any] = field(default_factory=dict)


def load_config(config_path: Path | str) -> Config:
    """Load configuration from YAML file."""
    path = Path(config_path)
    if not path.exists():
        return Config(agent_name="default")
    
    with open(path) as f:
        data = yaml.safe_load(f) or {}
    
    return Config(
        agent_name=data.get("agent_name", "default"),
        version=data.get("version", "1.0.0"),
        log_level=data.get("log_level", "INFO"),
        data_sources=data.get("data_sources", []),
        scoring_weights=data.get("scoring_weights", {}),
        rate_limits=data.get("rate_limits", {}),
        storage_path=data.get("storage_path", "./data"),
        extra=data.get("extra", {}),
    )


def save_config(config: Config, config_path: Path | str):
    """Save configuration to YAML file."""
    path = Path(config_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    
    data = {
        "agent_name": config.agent_name,
        "version": config.version,
        "log_level": config.log_level,
        "data_sources": config.data_sources,
        "scoring_weights": config.scoring_weights,
        "rate_limits": config.rate_limits,
        "storage_path": config.storage_path,
        "extra": config.extra,
    }
    
    with open(path, 'w') as f:
        yaml.dump(data, f, default_flow_style=False)
