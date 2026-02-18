"""
Court Records Client

Fetches public court records from open legal databases.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, AsyncIterator
from enum import Enum
import aiohttp
from loguru import logger

from core.ingestion.base import (
    BaseIngestionClient,
    IngestionResult,
    IngestionMetadata,
    IngestionError,
)


class CourtType(Enum):
    """Types of courts."""
    FEDERAL = "federal"
    STATE = "state"
    APPELLATE = "appellate"
    SUPREME = "supreme"
    BANKRUPTCY = "bankruptcy"
    DISTRICT = "district"


class CaseStatus(Enum):
    """Case status values."""
    OPEN = "open"
    CLOSED = "closed"
    APPEALED = "appealed"
    SETTLED = "settled"
    DISMISSED = "dismissed"


@dataclass
class CourtCase:
    """A court case record."""
    case_id: str
    case_number: str
    case_name: str
    court: str
    court_type: CourtType
    jurisdiction: str
    filed_date: datetime | None
    status: CaseStatus
    parties: list[dict[str, Any]]
    judges: list[str]
    case_type: str
    summary: str | None
    docket_entries: list[dict[str, Any]]
    source_url: str
    raw_data: dict = field(default_factory=dict)
    
    @classmethod
    def from_courtlistener(cls, data: dict) -> "CourtCase":
        """Parse CourtListener API response."""
        # Map court type
        court_type_map = {
            "F": CourtType.FEDERAL,
            "S": CourtType.STATE,
            "FB": CourtType.BANKRUPTCY,
            "FD": CourtType.DISTRICT,
        }
        
        # Parse dates
        filed_date = None
        if data.get("date_filed"):
            try:
                filed_date = datetime.fromisoformat(data["date_filed"])
            except ValueError:
                pass
        
        return cls(
            case_id=str(data.get("id", "")),
            case_number=data.get("docket_number", ""),
            case_name=data.get("case_name", ""),
            court=data.get("court", ""),
            court_type=court_type_map.get(
                data.get("court_type", ""), CourtType.FEDERAL
            ),
            jurisdiction=data.get("jurisdiction", ""),
            filed_date=filed_date,
            status=CaseStatus.OPEN if data.get("date_terminated") is None else CaseStatus.CLOSED,
            parties=data.get("parties", []),
            judges=data.get("assigned_to", []) if isinstance(data.get("assigned_to"), list) else [data.get("assigned_to", "")],
            case_type=data.get("nature_of_suit", ""),
            summary=data.get("syllabus"),
            docket_entries=data.get("docket_entries", []),
            source_url=f"https://www.courtlistener.com{data.get('absolute_url', '')}",
            raw_data=data,
        )


@dataclass
class Opinion:
    """A court opinion."""
    opinion_id: str
    case_name: str
    court: str
    date_filed: datetime | None
    author: str | None
    opinion_type: str
    text: str
    citations: list[str]
    cited_by: list[str]
    source_url: str
    raw_data: dict = field(default_factory=dict)
    
    @classmethod
    def from_courtlistener(cls, data: dict) -> "Opinion":
        """Parse CourtListener opinion response."""
        date_filed = None
        if data.get("date_filed"):
            try:
                date_filed = datetime.fromisoformat(data["date_filed"])
            except ValueError:
                pass
        
        return cls(
            opinion_id=str(data.get("id", "")),
            case_name=data.get("case_name", ""),
            court=data.get("court", ""),
            date_filed=date_filed,
            author=data.get("author"),
            opinion_type=data.get("type", ""),
            text=data.get("plain_text", "") or data.get("html", ""),
            citations=data.get("citations", []),
            cited_by=data.get("cited_by", []),
            source_url=f"https://www.courtlistener.com{data.get('absolute_url', '')}",
            raw_data=data,
        )


class CourtRecordsClient(BaseIngestionClient[CourtCase]):
    """
    Client for open court record databases.
    
    Primary sources:
    - CourtListener (Free Law Project)
    - RECAP archive
    - Public PACER data
    
    API Documentation: https://www.courtlistener.com/api/
    """
    
    BASE_URL = "https://www.courtlistener.com/api/rest/v3"
    
    def __init__(
        self,
        api_token: str | None = None,
        rate_limit_per_second: float = 2.0,
        timeout_seconds: float = 30.0,
    ):
        """
        Initialize court records client.
        
        Args:
            api_token: Optional CourtListener API token for higher limits
            rate_limit_per_second: Max requests per second
            timeout_seconds: Request timeout
        """
        super().__init__(
            name="courtlistener",
            rate_limit_per_second=rate_limit_per_second,
            timeout_seconds=timeout_seconds,
        )
        self._headers = {
            "Accept": "application/json",
        }
        if api_token:
            self._headers["Authorization"] = f"Token {api_token}"
    
    async def fetch(
        self,
        query: str,
        court_type: CourtType | None = None,
        date_filed_min: datetime | None = None,
        date_filed_max: datetime | None = None,
        page: int = 1,
    ) -> IngestionResult:
        """
        Search for court cases.
        
        Args:
            query: Search query (case names, parties, etc.)
            court_type: Filter by court type
            date_filed_min: Minimum filing date
            date_filed_max: Maximum filing date
            page: Page number
            
        Returns:
            IngestionResult with list of CourtCase objects
        """
        await self._rate_limit()
        
        start_time = datetime.utcnow()
        
        params = {
            "q": query,
            "page": page,
        }
        
        if date_filed_min:
            params["date_filed__gte"] = date_filed_min.strftime("%Y-%m-%d")
        if date_filed_max:
            params["date_filed__lte"] = date_filed_max.strftime("%Y-%m-%d")
        
        url = f"{self.BASE_URL}/dockets/"
        
        try:
            async with aiohttp.ClientSession(headers=self._headers) as session:
                async with session.get(
                    url,
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=self.timeout_seconds),
                ) as response:
                    response.raise_for_status()
                    data = await response.json()
            
            results = data.get("results", [])
            cases = [CourtCase.from_courtlistener(r) for r in results]
            
            duration = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            metadata = IngestionMetadata(
                source_name="courtlistener",
                source_url=url,
                processing_duration_ms=duration,
            )
            
            return IngestionResult(
                success=True,
                data=cases,
                metadata=metadata,
            )
            
        except aiohttp.ClientError as e:
            logger.error(f"CourtListener API error: {e}")
            raise IngestionError(str(e), source="courtlistener")
    
    async def search_opinions(
        self,
        query: str,
        court: str | None = None,
        date_filed_min: datetime | None = None,
        date_filed_max: datetime | None = None,
        page: int = 1,
    ) -> IngestionResult:
        """
        Search for court opinions.
        
        Args:
            query: Search query
            court: Court identifier
            date_filed_min: Minimum filing date
            date_filed_max: Maximum filing date
            page: Page number
            
        Returns:
            IngestionResult with list of Opinion objects
        """
        await self._rate_limit()
        
        params = {
            "q": query,
            "page": page,
        }
        
        if court:
            params["court"] = court
        if date_filed_min:
            params["date_filed__gte"] = date_filed_min.strftime("%Y-%m-%d")
        if date_filed_max:
            params["date_filed__lte"] = date_filed_max.strftime("%Y-%m-%d")
        
        url = f"{self.BASE_URL}/opinions/"
        
        try:
            async with aiohttp.ClientSession(headers=self._headers) as session:
                async with session.get(
                    url,
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=self.timeout_seconds),
                ) as response:
                    response.raise_for_status()
                    data = await response.json()
            
            results = data.get("results", [])
            opinions = [Opinion.from_courtlistener(r) for r in results]
            
            metadata = IngestionMetadata(
                source_name="courtlistener",
                source_url=url,
            )
            
            return IngestionResult(
                success=True,
                data=opinions,
                metadata=metadata,
            )
            
        except aiohttp.ClientError as e:
            logger.error(f"CourtListener opinions error: {e}")
            raise IngestionError(str(e), source="courtlistener")
    
    async def fetch_by_party(
        self,
        party_name: str,
        party_type: str = "any",
        page: int = 1,
    ) -> IngestionResult:
        """
        Search cases by party name.
        
        Args:
            party_name: Name of party
            party_type: "plaintiff", "defendant", or "any"
            page: Page number
            
        Returns:
            IngestionResult with list of CourtCase objects
        """
        query = f'"{party_name}"'
        return await self.fetch(query=query, page=page)
    
    async def stream(
        self,
        query: str,
        max_results: int = 500,
        **kwargs,
    ) -> AsyncIterator[CourtCase]:
        """
        Stream court cases.
        
        Args:
            query: Search query
            max_results: Maximum results
            **kwargs: Additional fetch parameters
            
        Yields:
            CourtCase objects
        """
        page = 1
        yielded = 0
        
        while yielded < max_results:
            result = await self.fetch(query=query, page=page, **kwargs)
            
            if not result.success or not result.data:
                break
            
            for case in result.data:
                yield case
                yielded += 1
                if yielded >= max_results:
                    break
            
            if len(result.data) < 20:  # Default page size
                break
            
            page += 1
    
    async def validate_connection(self) -> bool:
        """Test CourtListener API connectivity."""
        try:
            async with aiohttp.ClientSession(headers=self._headers) as session:
                async with session.get(
                    f"{self.BASE_URL}/dockets/",
                    params={"page_size": 1},
                    timeout=aiohttp.ClientTimeout(total=10.0),
                ) as response:
                    return response.status == 200
        except Exception as e:
            logger.warning(f"CourtListener connection test failed: {e}")
            return False
