"""Interview Intelligence Agent."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass 
class InterviewQuestion:
    question: str
    topic: str
    priority: int
    background: str
    follow_ups: list[str] = field(default_factory=list)


@dataclass
class InterviewBrief:
    subject_name: str
    subject_background: str
    questions: list[InterviewQuestion]
    key_topics: list[str]
    potential_contradictions: list[str]
    sources_used: list[str]
    generated_at: datetime = field(default_factory=datetime.utcnow)


class InterviewIntelligenceAgent:
    """Generate informed questions based on source research."""
    
    def __init__(self):
        self.briefs: dict[str, InterviewBrief] = {}
    
    async def prepare_interview(self, subject_name: str,
                               background_docs: list[str] = None,
                               topics: list[str] = None) -> InterviewBrief:
        questions = []
        
        # Generate topic-based questions
        for i, topic in enumerate(topics or ["general"]):
            questions.append(InterviewQuestion(
                question=f"Can you explain your involvement in {topic}?",
                topic=topic,
                priority=i + 1,
                background=f"Based on research about {topic}",
                follow_ups=["Can you provide more details?", "Who else was involved?"],
            ))
        
        brief = InterviewBrief(
            subject_name=subject_name,
            subject_background=f"Research summary for {subject_name}",
            questions=questions,
            key_topics=topics or [],
            potential_contradictions=[],
            sources_used=background_docs or [],
        )
        
        self.briefs[subject_name] = brief
        return brief
    
    async def add_question(self, subject_name: str, question: str,
                          topic: str = "general") -> bool:
        if subject_name in self.briefs:
            self.briefs[subject_name].questions.append(InterviewQuestion(
                question=question,
                topic=topic,
                priority=len(self.briefs[subject_name].questions) + 1,
                background="User-added question",
            ))
            return True
        return False
