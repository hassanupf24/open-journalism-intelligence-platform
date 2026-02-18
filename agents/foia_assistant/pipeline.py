"""FOIA Assistant Pipeline."""

from datetime import datetime, timedelta
import uuid
from agents.foia_assistant.schemas import (
    FOIARequest, RequestStatus, Agency, Jurisdiction, FOIATemplate
)


class FOIAStateMachine:
    """Deterministic state machine for FOIA request lifecycle."""
    
    TRANSITIONS = {
        RequestStatus.DRAFT: [RequestStatus.SUBMITTED],
        RequestStatus.SUBMITTED: [RequestStatus.ACKNOWLEDGED, RequestStatus.PROCESSING],
        RequestStatus.ACKNOWLEDGED: [RequestStatus.PROCESSING],
        RequestStatus.PROCESSING: [RequestStatus.PARTIAL_RESPONSE, RequestStatus.COMPLETE],
        RequestStatus.PARTIAL_RESPONSE: [RequestStatus.COMPLETE, RequestStatus.APPEALED],
        RequestStatus.COMPLETE: [RequestStatus.CLOSED, RequestStatus.APPEALED],
        RequestStatus.APPEALED: [RequestStatus.PROCESSING, RequestStatus.CLOSED],
        RequestStatus.CLOSED: [],
    }
    
    def can_transition(self, current: RequestStatus, target: RequestStatus) -> bool:
        return target in self.TRANSITIONS.get(current, [])
    
    def transition(self, request: FOIARequest, new_status: RequestStatus) -> bool:
        if self.can_transition(request.status, new_status):
            request.status = new_status
            request.add_event(f"Status changed to {new_status.value}")
            return True
        return False


class FOIATemplateEngine:
    """Generate FOIA request letters from templates."""
    
    FEDERAL_TEMPLATE = '''Dear FOIA Officer,

Pursuant to the Freedom of Information Act, 5 U.S.C. § 552, I request access to and copies of:

{records_description}

{date_range_clause}

I am willing to pay fees up to $25. Please contact me if the cost exceeds this amount.

If you deny any part of this request, please cite each specific exemption and explain how it applies.

Thank you for your assistance.

Sincerely,
{requester_name}
'''
    
    def generate_letter(self, subject: str, records: list[str],
                       date_range: tuple = None, requester_name: str = "[Your Name]") -> str:
        records_desc = "\n".join(f"- {r}" for r in records)
        date_clause = ""
        if date_range:
            date_clause = f"For records created between {date_range[0].strftime('%B %d, %Y')} and {date_range[1].strftime('%B %d, %Y')}."
        
        return self.FEDERAL_TEMPLATE.format(
            records_description=records_desc,
            date_range_clause=date_clause,
            requester_name=requester_name,
        )


class FOIAPipeline:
    """FOIA request processing pipeline."""
    
    def __init__(self):
        self.state_machine = FOIAStateMachine()
        self.template_engine = FOIATemplateEngine()
    
    def create_request(self, subject: str, agency_name: str,
                      records: list[str], jurisdiction: str = "federal") -> FOIARequest:
        agency = Agency(
            name=agency_name,
            jurisdiction=Jurisdiction(jurisdiction),
            response_days=20 if jurisdiction == "federal" else 10,
        )
        
        letter = self.template_engine.generate_letter(subject, records)
        
        request = FOIARequest(
            request_id=str(uuid.uuid4())[:8],
            subject=subject,
            agency=agency,
            status=RequestStatus.DRAFT,
            draft_letter=letter,
            records_requested=records,
            date_range=None,
        )
        request.add_event("Request created")
        return request
    
    def submit_request(self, request: FOIARequest) -> bool:
        if self.state_machine.transition(request, RequestStatus.SUBMITTED):
            request.submitted_date = datetime.utcnow()
            request.response_due = request.submitted_date + timedelta(days=request.agency.response_days)
            return True
        return False
