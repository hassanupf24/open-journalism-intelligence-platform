"""Story Angle Generator Pipeline."""

from datetime import datetime
import uuid

from loguru import logger
from core.explainability import AuditTrail, AuditCategory
from agents.story_angle_generator.schemas import StoryAngle, AngleSet, AngleType


class AngleTemplateEngine:
    """Generate story angles from templates and analysis."""

    TEMPLATES = {
        AngleType.INVESTIGATIVE: [
            ("The hidden cost of {topic}", "Examining undisclosed financial impacts"),
            ("Who profits from {topic}?", "Following the money behind the issue"),
            ("What {topic} documents reveal", "Analysis of public records"),
        ],
        AngleType.DATA_DRIVEN: [
            ("The data behind {topic}", "Data-driven investigation using public datasets"),
            ("{topic} by the numbers", "Statistical analysis revealing patterns"),
            ("Mapping {topic}", "Geographic analysis of the issue"),
        ],
        AngleType.HUMAN_INTEREST: [
            ("{topic}: A community's story", "How real people are affected"),
            ("Living with {topic}", "First-person accounts and experiences"),
            ("The faces behind {topic}", "Human impact beyond the statistics"),
        ],
        AngleType.ACCOUNTABILITY: [
            ("Who is responsible for {topic}?", "Holding decision-makers accountable"),
            ("{topic}: Promises vs. reality", "Tracking commitments against outcomes"),
            ("The oversight gap in {topic}", "Examining regulatory failures"),
        ],
        AngleType.EXPLAINER: [
            ("How {topic} actually works", "Breaking down complex systems"),
            ("{topic} explained: What you need to know", "Essential context for readers"),
            ("Why {topic} matters now", "Connecting current events to broader context"),
        ],
        AngleType.FOLLOW_UP: [
            ("{topic}: five years later", "Follow-up and accountability check"),
            ("Whatever happened with {topic}?", "Revisiting unresolved stories"),
            ("{topic}: the aftermath", "Long-term consequences and outcomes"),
        ],
    }

    def generate(self, topic: str, context: str = "",
                 count: int = 5,
                 angle_types: list[AngleType] = None) -> list[StoryAngle]:
        """Generate story angles for a topic."""
        angles = []
        types = angle_types or list(AngleType)
        priority = 0

        for angle_type in types:
            templates = self.TEMPLATES.get(angle_type, [])
            for headline_t, desc_t in templates:
                if len(angles) >= count:
                    break

                headline = headline_t.format(topic=topic)
                description = desc_t

                # Add context refinement
                if context:
                    description += f" | Context: {context[:100]}"

                questions = self._generate_questions(topic, angle_type)
                sources = self._suggest_sources(angle_type)

                angles.append(StoryAngle(
                    angle_id=str(uuid.uuid4())[:8],
                    headline=headline,
                    description=description,
                    angle_type=angle_type,
                    uniqueness_score=max(0.3, 0.9 - priority * 0.08),
                    data_hooks=[f"Public data on {topic}", f"{angle_type.value} records"],
                    potential_sources=sources,
                    related_topics=[topic],
                    key_questions=questions,
                ))
                priority += 1

            if len(angles) >= count:
                break

        return angles[:count]

    def _generate_questions(self, topic: str, angle_type: AngleType) -> list[str]:
        base = [f"What does available data show about {topic}?"]
        if angle_type == AngleType.ACCOUNTABILITY:
            base.extend([
                "Who made the key decisions?",
                "What oversight mechanisms exist?",
                "Were promised outcomes achieved?",
            ])
        elif angle_type == AngleType.INVESTIGATIVE:
            base.extend([
                "What do financial records reveal?",
                "Are there conflicts of interest?",
                "What has been concealed from the public?",
            ])
        elif angle_type == AngleType.DATA_DRIVEN:
            base.extend([
                "What trends emerge from the data?",
                "How does this compare to benchmarks?",
                "What outliers deserve investigation?",
            ])
        return base

    def _suggest_sources(self, angle_type: AngleType) -> list[str]:
        sources = {
            AngleType.INVESTIGATIVE: ["public records", "financial disclosures", "court documents"],
            AngleType.DATA_DRIVEN: ["government datasets", "census data", "regulatory reports"],
            AngleType.HUMAN_INTEREST: ["affected community members", "advocates", "family members"],
            AngleType.ACCOUNTABILITY: ["officials", "oversight bodies", "previous commitments"],
            AngleType.EXPLAINER: ["subject matter experts", "academic research", "policy analysts"],
            AngleType.FOLLOW_UP: ["original sources", "affected parties", "implementers"],
        }
        return sources.get(angle_type, ["experts", "public records"])


class StoryAngleGeneratorPipeline:
    """Full story angle generation pipeline."""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.template_engine = AngleTemplateEngine()
        self.audit = AuditTrail("story_angle_generator")
        self.generated_angles: list[StoryAngle] = []

    async def generate(self, topic: str, context: str = "",
                       count: int = 5,
                       angle_types: list[AngleType] = None) -> AngleSet:
        """Generate story angles for a topic."""
        start_time = datetime.utcnow()

        angles = self.template_engine.generate(topic, context, count, angle_types)
        self.generated_angles.extend(angles)

        angle_set = AngleSet(
            topic=topic,
            angles=angles,
            context=context,
        )

        duration = (datetime.utcnow() - start_time).total_seconds() * 1000
        self.audit.log(
            operation="generate_angles",
            category=AuditCategory.PROCESSING,
            input_summary=f"Topic: {topic}",
            output_summary=f"Generated {len(angles)} angles",
            duration_ms=duration,
        )

        return angle_set

    async def refine_angle(self, angle_id: str, feedback: str) -> StoryAngle | None:
        """Refine an existing angle based on feedback."""
        for angle in self.generated_angles:
            if angle.angle_id == angle_id:
                angle.description += f"\nRefinement: {feedback}"
                return angle
        return None
