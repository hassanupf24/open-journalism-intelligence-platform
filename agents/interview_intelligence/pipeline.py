"""Interview Intelligence Pipeline - Interview preparation and analysis."""

from datetime import datetime
import re
import uuid

from loguru import logger

from core.nlp import EntityExtractor, TextProcessor, ClaimExtractor
from core.explainability import AuditTrail, AuditCategory
from agents.interview_intelligence.schemas import (
    InterviewQuestion, TimelineEvent, Contradiction, InterviewBrief,
    QuestionType,
)


class TimelineReconstructor:
    """Extract and reconstruct timelines from documents."""

    DATE_PATTERNS = [
        (re.compile(r'(\d{4}-\d{2}-\d{2})'), "%Y-%m-%d"),
        (re.compile(r'(\d{1,2}/\d{1,2}/\d{4})'), "%m/%d/%Y"),
        (re.compile(r'(\w+ \d{1,2},? \d{4})'), None),
    ]

    def extract_timeline(self, text: str, source: str = "") -> list[TimelineEvent]:
        """Extract dated events from text."""
        events = []
        sentences = text.split(".")

        for sentence in sentences:
            for pattern, fmt in self.DATE_PATTERNS:
                matches = pattern.findall(sentence)
                for match in matches:
                    events.append(TimelineEvent(
                        date=match,
                        description=sentence.strip()[:200],
                        source=source,
                        significance=0.5,
                    ))

        # Sort by date string
        events.sort(key=lambda e: str(e.date))
        return events


class ContradictionDetector:
    """Detect contradictions between statements."""

    NEGATION_WORDS = {"not", "never", "no", "didn't", "doesn't", "wasn't", "weren't", "deny", "denied"}
    CERTAINTY_WORDS = {"always", "never", "every", "none", "all"}

    def detect(self, statements: list[dict]) -> list[Contradiction]:
        """Detect contradictions between pairs of statements."""
        contradictions = []

        for i, s1 in enumerate(statements):
            for j, s2 in enumerate(statements):
                if j <= i:
                    continue

                text1 = s1.get("text", "").lower()
                text2 = s2.get("text", "").lower()

                # Check for negation contradictions
                words1 = set(text1.split())
                words2 = set(text2.split())
                shared = words1 & words2 - {"the", "a", "an", "is", "was", "and", "or", "to", "of"}

                negation1 = words1 & self.NEGATION_WORDS
                negation2 = words2 & self.NEGATION_WORDS

                if shared and len(shared) > 3 and (negation1 != negation2):
                    contradictions.append(Contradiction(
                        statement_1=s1.get("text", ""),
                        source_1=s1.get("source", ""),
                        statement_2=s2.get("text", ""),
                        source_2=s2.get("source", ""),
                        description=f"Potential negation contradiction on: {', '.join(list(shared)[:5])}",
                        severity=0.7,
                    ))

                # Check for certainty word conflicts
                cert1 = words1 & self.CERTAINTY_WORDS
                cert2 = words2 & self.CERTAINTY_WORDS
                if cert1 and cert2 and cert1 != cert2 and shared:
                    contradictions.append(Contradiction(
                        statement_1=s1.get("text", ""),
                        source_1=s1.get("source", ""),
                        statement_2=s2.get("text", ""),
                        source_2=s2.get("source", ""),
                        description=f"Conflicting certainty claims: {cert1} vs {cert2}",
                        severity=0.6,
                    ))

        return contradictions


class QuestionGenerator:
    """Generate interview questions based on research."""

    ACCOUNTABILITY_TEMPLATES = [
        "Records show {}. Can you explain your involvement?",
        "According to {}, this occurred on your watch. What is your response?",
        "Documents indicate {}. How do you account for this?",
    ]

    CLARIFICATION_TEMPLATES = [
        "You previously stated {}. Can you elaborate on that?",
        "There appears to be a discrepancy regarding {}. Can you clarify?",
        "Sources suggest {}. Is this accurate?",
    ]

    TIMELINE_TEMPLATES = [
        "Walk me through what happened with {} from your perspective.",
        "When did you first become aware of {}?",
        "What was your role in {} at that time?",
    ]

    def generate(self, topics: list[str],
                 background_text: str = "",
                 contradictions: list[Contradiction] = None,
                 timeline: list[TimelineEvent] = None) -> list[InterviewQuestion]:
        """Generate questions based on research materials."""
        questions = []
        priority = 1

        # Topic-based questions
        for topic in topics:
            questions.append(InterviewQuestion(
                question=f"Can you describe your involvement in {topic}?",
                topic=topic,
                priority=priority,
                background=f"Based on research about {topic}",
                question_type=QuestionType.OPEN_ENDED,
                follow_ups=[
                    "Can you provide more specific details?",
                    "Who else was involved in this?",
                    "What documentation exists?",
                ],
            ))
            priority += 1

        # Contradiction-based accountability questions
        for contra in (contradictions or []):
            questions.append(InterviewQuestion(
                question=f"You stated '{contra.statement_1[:80]}', but records show "
                         f"'{contra.statement_2[:80]}'. Can you explain this discrepancy?",
                topic="accountability",
                priority=priority,
                background=contra.description,
                question_type=QuestionType.ACCOUNTABILITY,
                follow_ups=["Do you stand by your original statement?"],
            ))
            priority += 1

        # Timeline-based questions
        if timeline:
            key_events = [e for e in timeline if e.significance > 0.5][:3]
            for event in key_events:
                questions.append(InterviewQuestion(
                    question=f"Regarding the event on {event.date}: {event.description[:80]}. "
                             f"What was your role?",
                    topic="timeline",
                    priority=priority,
                    background=f"Source: {event.source}",
                    question_type=QuestionType.TIMELINE,
                    follow_ups=["Were you aware this was happening?"],
                ))
                priority += 1

        return questions


class InterviewIntelligencePipeline:
    """Full interview preparation pipeline."""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.timeline_reconstructor = TimelineReconstructor()
        self.contradiction_detector = ContradictionDetector()
        self.question_generator = QuestionGenerator()
        self.audit = AuditTrail("interview_intelligence")

    async def prepare(self, subject_name: str,
                      background_docs: list[str] = None,
                      topics: list[str] = None,
                      statements: list[dict] = None) -> InterviewBrief:
        """Prepare a complete interview brief."""
        start_time = datetime.utcnow()
        topics = topics or ["general"]
        background_docs = background_docs or []
        statements = statements or []

        # Reconstruct timeline
        timeline = []
        for doc in background_docs:
            timeline.extend(self.timeline_reconstructor.extract_timeline(doc, "background"))

        # Detect contradictions
        contradictions = self.contradiction_detector.detect(statements)

        # Generate questions
        all_text = " ".join(background_docs)
        questions = self.question_generator.generate(
            topics, all_text, contradictions, timeline,
        )

        brief = InterviewBrief(
            subject_name=subject_name,
            subject_background=f"Research summary for {subject_name} across {len(background_docs)} documents",
            questions=questions,
            key_topics=topics,
            timeline=timeline,
            potential_contradictions=contradictions,
            sources_used=background_docs[:10],
        )

        duration = (datetime.utcnow() - start_time).total_seconds() * 1000
        self.audit.log(
            operation="prepare_interview",
            category=AuditCategory.PROCESSING,
            input_summary=f"Subject: {subject_name}, {len(topics)} topics",
            output_summary=f"{len(questions)} questions, {len(contradictions)} contradictions",
            duration_ms=duration,
        )

        return brief
