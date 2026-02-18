"""FOIA Assistant Explainability."""

from agents.foia_assistant.schemas import FOIARequest
from core.explainability import Explanation


class FOIAExplainer:
    def explain_request_status(self, request: FOIARequest) -> Explanation:
        steps = [
            f"Request created for: {request.subject}",
            f"Agency: {request.agency.name}",
            f"Current status: {request.status.value}",
        ]
        if request.submitted_date:
            steps.append(f"Submitted: {request.submitted_date.strftime('%Y-%m-%d')}")
        if request.response_due:
            days = request.days_until_due()
            steps.append(f"Response due in {days} days")
        
        return Explanation(
            title=f"FOIA Request: {request.subject}",
            summary=f"Status: {request.status.value}",
            reasoning_steps=steps,
            evidence_links=[],
            confidence=1.0,
            uncertainty_factors=[],
        )
