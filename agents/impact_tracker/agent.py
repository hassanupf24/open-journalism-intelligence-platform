"""Impact Tracker Agent."""

from dataclasses import dataclass, field
from datetime import datetime
import uuid


@dataclass
class ImpactMetric:
    metric_type: str
    value: float
    description: str
    source_url: str | None = None


@dataclass
class TrackedStory:
    story_id: str
    title: str
    published_date: datetime
    metrics: list[ImpactMetric] = field(default_factory=list)
    citations: list[str] = field(default_factory=list)
    policy_responses: list[str] = field(default_factory=list)


class ImpactTrackerAgent:
    """Measure story impact with citation tracking."""
    
    def __init__(self):
        self.stories: dict[str, TrackedStory] = {}
    
    async def track_story(self, title: str, url: str,
                         published_date: datetime = None) -> str:
        story = TrackedStory(
            story_id=str(uuid.uuid4())[:8],
            title=title,
            published_date=published_date or datetime.utcnow(),
        )
        self.stories[story.story_id] = story
        return story.story_id
    
    async def add_citation(self, story_id: str, citation_url: str) -> bool:
        if story_id in self.stories:
            self.stories[story_id].citations.append(citation_url)
            return True
        return False
    
    async def add_policy_response(self, story_id: str, response: str) -> bool:
        if story_id in self.stories:
            self.stories[story_id].policy_responses.append(response)
            return True
        return False
    
    async def get_impact_report(self, story_id: str) -> dict:
        if story_id not in self.stories:
            return {}
        
        story = self.stories[story_id]
        return {
            "title": story.title,
            "published": story.published_date.isoformat(),
            "citation_count": len(story.citations),
            "policy_responses": len(story.policy_responses),
            "citations": story.citations,
            "responses": story.policy_responses,
        }
