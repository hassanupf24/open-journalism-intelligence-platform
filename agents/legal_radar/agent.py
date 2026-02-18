"""Legal Radar Agent."""

from core.ingestion import CourtRecordsClient


class LegalRadarAgent:
    """Monitor court dockets and legal filings."""
    
    def __init__(self):
        self.court_client = CourtRecordsClient()
        self.watched_entities: list[str] = []
        self.watched_cases: list[str] = []
    
    async def search_cases(self, query: str, court_type: str = None) -> list:
        result = await self.court_client.search_cases(query=query, court=court_type)
        return result.data if result.success else []
    
    async def watch_entity(self, entity_name: str) -> bool:
        self.watched_entities.append(entity_name)
        return True
    
    async def watch_case(self, case_id: str) -> bool:
        self.watched_cases.append(case_id)
        return True
    
    async def check_updates(self) -> list:
        updates = []
        for case_id in self.watched_cases:
            result = await self.court_client.fetch_case(case_id)
            if result.success:
                updates.append(result.data)
        return updates
