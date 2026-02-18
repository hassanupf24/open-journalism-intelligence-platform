"""Story Angle Generator Explainability."""

from agents.story_angle_generator.schemas import AngleSet
from core.explainability import Explanation, ExplanationGenerator


class StoryAngleGeneratorExplainer:
    def __init__(self):
        self.generator = ExplanationGenerator("story_angle_generator")

    def explain_angles(self, angle_set: AngleSet) -> Explanation:
        steps = [
            f"Generated story angles for: {angle_set.topic}",
            f"Total angles: {len(angle_set.angles)}",
        ]

        if angle_set.context:
            steps.append(f"Context provided: {angle_set.context[:100]}")

        for i, angle in enumerate(angle_set.angles, 1):
            steps.append(
                f"\n  {i}. [{angle.angle_type.value}] {angle.headline}\n"
                f"     Uniqueness: {angle.uniqueness_score:.2f}\n"
                f"     Key questions: {len(angle.key_questions)}\n"
                f"     Suggested sources: {', '.join(angle.potential_sources[:3])}"
            )

        return Explanation(
            title=f"Story Angles: {angle_set.topic}",
            summary=f"Generated {len(angle_set.angles)} story angles across multiple categories",
            reasoning_steps=steps,
            evidence_links=[],
            confidence=0.7,
            uncertainty_factors=[
                "Angles are template-based starting points requiring editorial refinement",
                "Source suggestions should be verified for current availability",
            ],
        )
