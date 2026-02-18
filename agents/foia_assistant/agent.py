"""FOIA Assistant Agent."""

from pathlib import Path
import yaml
from agents.foia_assistant.pipeline import FOIAPipeline
from agents.foia_assistant.schemas import FOIARequest, RequestStatus


class FOIAAssistantAgent:
    """FOIA Assistant Agent - Manage records requests end-to-end."""
    
    def __init__(self, config_path: Path = None):
        self.config = self._load_config(config_path)
        self.pipeline = FOIAPipeline()
        self.requests: dict[str, FOIARequest] = {}
    
    def _load_config(self, config_path: Path = None) -> dict:
        if config_path is None:
            config_path = Path(__file__).parent / "config.yaml"
        if config_path.exists():
            with open(config_path) as f:
                return yaml.safe_load(f) or {}
        return {}
    
    async def create_request(self, subject: str, agency: str,
                            records: list[str] = None, jurisdiction: str = "federal") -> FOIARequest:
        if records is None:
            records = [f"All records related to {subject}"]
        
        request = self.pipeline.create_request(subject, agency, records, jurisdiction)
        self.requests[request.request_id] = request
        return request
    
    async def submit_request(self, request_id: str) -> bool:
        if request_id in self.requests:
            return self.pipeline.submit_request(self.requests[request_id])
        return False
    
    async def get_request(self, request_id: str) -> FOIARequest | None:
        return self.requests.get(request_id)
    
    async def list_requests(self, status: RequestStatus = None) -> list[FOIARequest]:
        requests = list(self.requests.values())
        if status:
            requests = [r for r in requests if r.status == status]
        return requests
    
    async def get_pending_deadlines(self) -> list[dict]:
        deadlines = []
        for request in self.requests.values():
            days = request.days_until_due()
            if days is not None and days <= 7:
                deadlines.append({
                    "request_id": request.request_id,
                    "subject": request.subject,
                    "days_until_due": days,
                    "agency": request.agency.name,
                })
        return sorted(deadlines, key=lambda x: x["days_until_due"])
