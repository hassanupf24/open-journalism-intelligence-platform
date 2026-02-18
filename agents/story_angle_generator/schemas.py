"""Story Angle Generator Schemas."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class AngleType(Enum):
    INVESTIGATIVE = "investigative"
    DATA_DRIVEN = "data_driven"
    HUMAN_INTEREST = "human_interest"
    ACCOUNTABILITY = "accountability"
    EXPLAINER = "explainer"
    FOLLOW_UP = "follow_up"


@dataclass
class StoryAngle:
    """A generated story angle with supporting data."""
    angle_id: str
    headline: str
    description: str
    angle_type: AngleType
    uniqueness_score: float
    data_hooks: list[str]
    potential_sources: list[str]
    related_topics: list[str]
    key_questions: list[str] = field(default_factory=list)
    evidence_links: list[str] = field(default_factory=list)
    generated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class AngleSet:
    """A set of generated angles for a topic."""
    topic: str
    angles: list[StoryAngle]
    context: str
    generated_at: datetime = field(default_factory=datetime.utcnow)

    def get_summary(self) -> str:
        lines = [f"Story Angles for: {self.topic}", f"Generated {len(self.angles)} angles:"]
        for i, angle in enumerate(self.angles, 1):
            lines.append(f"  {i}. [{angle.angle_type.value}] {angle.headline} (score: {angle.uniqueness_score:.2f})")
        return "\n".join(lines)
