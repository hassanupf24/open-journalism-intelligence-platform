"""
Crossref API Client

Fetches publication metadata from Crossref for citation analysis
and author credibility assessment.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, AsyncIterator
import aiohttp
from loguru import logger

from core.ingestion.base import (
    BaseIngestionClient,
    IngestionResult,
    IngestionMetadata,
    IngestionError,
    RateLimitError,
)


@dataclass
class CrossrefWork:
    """A scholarly work from Crossref."""
    doi: str
    title: str
    authors: list[dict[str, str]]
    published_date: datetime | None
    journal: str | None
    citation_count: int
    abstract: str | None
    subjects: list[str]
    references: list[str]
    url: str
    raw_data: dict = field(default_factory=dict)
    
    @classmethod
    def from_api_response(cls, data: dict) -> "CrossrefWork":
        """Parse Crossref API response into CrossrefWork."""
        # Extract publication date
        pub_date = None
        if "published" in data:
            date_parts = data["published"].get("date-parts", [[]])[0]
            if len(date_parts) >= 3:
                pub_date = datetime(date_parts[0], date_parts[1], date_parts[2])
            elif len(date_parts) >= 1:
                pub_date = datetime(date_parts[0], 1, 1)
        
        # Extract authors
        authors = []
        for author in data.get("author", []):
            authors.append({
                "given": author.get("given", ""),
                "family": author.get("family", ""),
                "affiliation": ", ".join(
                    aff.get("name", "") for aff in author.get("affiliation", [])
                ),
                "orcid": author.get("ORCID", ""),
            })
        
        return cls(
            doi=data.get("DOI", ""),
            title=data.get("title", [""])[0] if data.get("title") else "",
            authors=authors,
            published_date=pub_date,
            journal=data.get("container-title", [""])[0] if data.get("container-title") else None,
            citation_count=data.get("is-referenced-by-count", 0),
            abstract=data.get("abstract"),
            subjects=data.get("subject", []),
            references=[ref.get("DOI", "") for ref in data.get("reference", []) if ref.get("DOI")],
            url=data.get("URL", f"https://doi.org/{data.get('DOI', '')}"),
            raw_data=data,
        )


class CrossrefClient(BaseIngestionClient[CrossrefWork]):
    """
    Client for the Crossref REST API.
    
    Provides access to scholarly publication metadata for:
    - Citation network analysis
    - Author publication history
    - Expertise verification
    
    API Documentation: https://api.crossref.org/swagger-ui/index.html
    """
    
    BASE_URL = "https://api.crossref.org"
    
    def __init__(
        self,
        mailto: str = "ojip@example.org",
        rate_limit_per_second: float = 10.0,  # Polite pool with mailto
        timeout_seconds: float = 30.0,
    ):
        """
        Initialize Crossref client.
        
        Args:
            mailto: Email for polite pool access (higher rate limits)
            rate_limit_per_second: Max requests per second
            timeout_seconds: Request timeout
        """
        super().__init__(
            name="crossref",
            rate_limit_per_second=rate_limit_per_second,
            timeout_seconds=timeout_seconds,
        )
        self.mailto = mailto
        self._headers = {
            "User-Agent": f"OJIP/1.0 (mailto:{mailto})",
            "Accept": "application/json",
        }
    
    async def fetch(
        self,
        query: str,
        rows: int = 20,
        offset: int = 0,
        filter_params: dict[str, str] | None = None,
        sort: str = "relevance",
    ) -> IngestionResult:
        """
        Search for works in Crossref.
        
        Args:
            query: Search query (searches titles, authors, abstracts)
            rows: Number of results to return (max 1000)
            offset: Pagination offset
            filter_params: Crossref filter parameters
            sort: Sort order (relevance, published, updated, citations)
            
        Returns:
            IngestionResult with list of CrossrefWork objects
        """
        await self._rate_limit()
        
        start_time = datetime.utcnow()
        params = {
            "query": query,
            "rows": min(rows, 1000),
            "offset": offset,
            "sort": sort,
            "mailto": self.mailto,
        }
        
        if filter_params:
            params["filter"] = ",".join(f"{k}:{v}" for k, v in filter_params.items())
        
        url = f"{self.BASE_URL}/works"
        
        try:
            async with aiohttp.ClientSession(headers=self._headers) as session:
                async with session.get(
                    url,
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=self.timeout_seconds),
                ) as response:
                    if response.status == 429:
                        raise RateLimitError("crossref", retry_after=60.0)
                    
                    response.raise_for_status()
                    data = await response.json()
            
            items = data.get("message", {}).get("items", [])
            works = [CrossrefWork.from_api_response(item) for item in items]
            
            duration = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            metadata = IngestionMetadata(
                source_name="crossref",
                source_url=url,
                processing_duration_ms=duration,
            )
            
            return IngestionResult(
                success=True,
                data=works,
                metadata=metadata,
            )
            
        except aiohttp.ClientError as e:
            logger.error(f"Crossref API error: {e}")
            raise IngestionError(str(e), source="crossref")
    
    async def fetch_by_doi(self, doi: str) -> IngestionResult:
        """
        Fetch a specific work by DOI.
        
        Args:
            doi: Digital Object Identifier
            
        Returns:
            IngestionResult with single CrossrefWork
        """
        await self._rate_limit()
        
        url = f"{self.BASE_URL}/works/{doi}"
        
        try:
            async with aiohttp.ClientSession(headers=self._headers) as session:
                async with session.get(
                    url,
                    timeout=aiohttp.ClientTimeout(total=self.timeout_seconds),
                ) as response:
                    response.raise_for_status()
                    data = await response.json()
            
            work = CrossrefWork.from_api_response(data.get("message", {}))
            
            metadata = IngestionMetadata(
                source_name="crossref",
                source_url=url,
            )
            
            return IngestionResult(
                success=True,
                data=work,
                metadata=metadata,
            )
            
        except aiohttp.ClientError as e:
            logger.error(f"Crossref DOI lookup error: {e}")
            raise IngestionError(str(e), source="crossref")
    
    async def fetch_author_works(
        self,
        author_name: str,
        orcid: str | None = None,
        rows: int = 100,
    ) -> IngestionResult:
        """
        Fetch all works by an author.
        
        Args:
            author_name: Author name to search
            orcid: Optional ORCID ID for precise matching
            rows: Maximum number of works to return
            
        Returns:
            IngestionResult with list of CrossrefWork objects
        """
        if orcid:
            filter_params = {"orcid": orcid}
            query = ""
        else:
            filter_params = None
            query = f'author:"{author_name}"'
        
        return await self.fetch(
            query=query,
            rows=rows,
            filter_params=filter_params,
            sort="published",
        )
    
    async def stream(
        self,
        query: str,
        max_results: int = 1000,
        **kwargs,
    ) -> AsyncIterator[CrossrefWork]:
        """
        Stream works from Crossref for large result sets.
        
        Args:
            query: Search query
            max_results: Maximum total results to stream
            **kwargs: Additional fetch parameters
            
        Yields:
            CrossrefWork objects
        """
        offset = 0
        batch_size = 100
        yielded = 0
        
        while yielded < max_results:
            result = await self.fetch(
                query=query,
                rows=min(batch_size, max_results - yielded),
                offset=offset,
                **kwargs,
            )
            
            if not result.success or not result.data:
                break
            
            for work in result.data:
                yield work
                yielded += 1
                if yielded >= max_results:
                    break
            
            if len(result.data) < batch_size:
                break
            
            offset += batch_size
    
    async def validate_connection(self) -> bool:
        """Test Crossref API connectivity."""
        try:
            async with aiohttp.ClientSession(headers=self._headers) as session:
                async with session.get(
                    f"{self.BASE_URL}/works",
                    params={"rows": 1},
                    timeout=aiohttp.ClientTimeout(total=10.0),
                ) as response:
                    return response.status == 200
        except Exception as e:
            logger.warning(f"Crossref connection test failed: {e}")
            return False
