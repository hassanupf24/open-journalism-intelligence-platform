"""Story Angle Generator Agent."""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class StoryAngle:
    angle_id: str
    headline: str
    description: str
    uniqueness_score: float
    data_hooks: list[str]
    potential_sources: list[str]
    related_topics: list[str]
    generated_at: datetime = field(default_factory=datetime.utcnow)


class StoryAngleGeneratorAgent:
    """Suggest fresh story angles based on data trends."""
    
    def __init__(self):
        self.generated_angles: list[StoryAngle] = []
    
    async def generate_angles(self, topic: str,
                             context: str = "",
                             count: int = 5) -> list[StoryAngle]:
        import uuid
        angles = []
        
        templates = [
            ("The hidden cost of {}", "Examining financial impacts"),
            ("Who benefits from {}?", "Following the money"),
            ("{}: A local perspective", "Human interest angle"),
            ("The data behind {}", "Data-driven investigation"),
            ("{} five years later", "Follow-up and accountability"),
        ]
        
        for i, (headline_t, desc_t) in enumerate(templates[:count]):
            angle = StoryAngle(
                angle_id=str(uuid.uuid4())[:8],
                headline=headline_t.format(topic),
                description=desc_t,
                uniqueness_score=0.8 - (i * 0.1),
                data_hooks=[f"public data on {topic}"],
                potential_sources=["experts", "affected community members"],
                related_topics=[topic],
            )
            angles.append(angle)
        
        self.generated_angles.extend(angles)
        return angles
    
    async def refine_angle(self, angle_id: str, feedback: str) -> StoryAngle | None:
        for angle in self.generated_angles:
            if angle.angle_id == angle_id:
                angle.description += f"\nRefinement: {feedback}"
                return angle
        return None
