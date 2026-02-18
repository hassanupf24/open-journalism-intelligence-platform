"""Whistleblower Intake Explainability - Explanations for secure intake."""

from agents.whistleblower_intake.schemas import SecureSubmission, IntakeReport
from core.explainability import Explanation, ExplanationGenerator


class WhistleblowerIntakeExplainer:
    """Generate explanations for Whistleblower Intake operations."""

    def __init__(self):
        self.generator = ExplanationGenerator("whistleblower_intake")

    def explain_submission(self, submission: SecureSubmission) -> Explanation:
        """Explain how a submission was processed."""
        steps = [
            f"Received submission: {submission.submission_id}",
            f"Content hashed using SHA-256: {submission.content_hash[:16]}...",
            f"Metadata stripped: {'Yes' if submission.metadata_stripped else 'No'}",
            f"Encrypted at rest: {'Yes' if submission.encrypted else 'No'}",
            f"Auto-classified priority: {submission.priority.value}",
            f"Auto-classified category: {submission.category.value}",
            f"Word count: {submission.word_count}",
        ]

        uncertainty = [
            "Priority classification is keyword-based and may not reflect true urgency",
            "Category classification is automated and should be reviewed",
        ]

        return Explanation(
            title=f"Submission Processing: {submission.submission_id}",
            summary=f"Securely received and classified as {submission.priority.value} priority",
            reasoning_steps=steps,
            evidence_links=[],
            confidence=0.9 if submission.encrypted and submission.metadata_stripped else 0.7,
            uncertainty_factors=uncertainty,
        )

    def explain_report(self, report: IntakeReport) -> Explanation:
        """Explain an intake report."""
        steps = [
            f"Generated report for {report.total_submissions} submissions",
        ]

        if report.by_status:
            steps.append("Status breakdown:")
            for status, count in report.by_status.items():
                steps.append(f"  {status}: {count}")

        if report.by_priority:
            steps.append("Priority breakdown:")
            for priority, count in report.by_priority.items():
                steps.append(f"  {priority}: {count}")

        if report.oldest_unreviewed:
            steps.append(f"⚠️ Oldest unreviewed: {report.oldest_unreviewed.isoformat()}")

        return Explanation(
            title="Intake Report Summary",
            summary=f"{report.total_submissions} total submissions",
            reasoning_steps=steps,
            evidence_links=[],
            confidence=1.0,
            uncertainty_factors=[],
        )
