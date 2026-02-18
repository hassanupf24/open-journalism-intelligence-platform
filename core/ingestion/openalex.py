"""
OpenAlex API Client

Fetches academic entity data from OpenAlex for source discovery
and expertise verification.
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
class OpenAlexAuthor:
    """An author entity from OpenAlex."""
    id: str
    display_name: str
    orcid: str | None
    works_count: int
    cited_by_count: int
    h_index: int | None
    affiliations: list[dict[str, Any]]
    concepts: list[dict[str, Any]]  # Research topics
    last_known_institution: dict[str, Any] | None
    works_api_url: str
    raw_data: dict = field(default_factory=dict)
    
    @classmethod
    def from_api_response(cls, data: dict) -> "OpenAlexAuthor":
        """Parse OpenAlex API response into OpenAlexAuthor."""
        # Extract h-index from summary stats
        summary = data.get("summary_stats", {})
        
        return cls(
            id=data.get("id", ""),
            display_name=data.get("display_name", ""),
            orcid=data.get("orcid"),
            works_count=data.get("works_count", 0),
            cited_by_count=data.get("cited_by_count", 0),
            h_index=summary.get("h_index"),
            affiliations=data.get("affiliations", []),
            concepts=data.get("x_concepts", []),
            last_known_institution=data.get("last_known_institution"),
            works_api_url=data.get("works_api_url", ""),
            raw_data=data,
        )


@dataclass
class OpenAlexWork:
    """A scholarly work from OpenAlex."""
    id: str
    doi: str | None
    title: str
    publication_year: int | None
    publication_date: str | None
    type: str
    cited_by_count: int
    is_retracted: bool
    is_oa: bool
    concepts: list[dict[str, Any]]
    authors: list[dict[str, Any]]
    institutions: list[dict[str, Any]]
    abstract: str | None
    primary_location: dict[str, Any] | None
    raw_data: dict = field(default_factory=dict)
    
    @classmethod
    def from_api_response(cls, data: dict) -> "OpenAlexWork":
        """Parse OpenAlex API response into OpenAlexWork."""
        # Extract abstract from inverted index if present
        abstract = None
        if data.get("abstract_inverted_index"):
            # Reconstruct abstract from inverted index
            inv_index = data["abstract_inverted_index"]
            words = []
            for word, positions in inv_index.items():
                for pos in positions:
                    words.append((pos, word))
            words.sort(key=lambda x: x[0])
            abstract = " ".join(w[1] for w in words)
        
        # Extract authors with institutions
        authorships = []
        institutions = []
        for authorship in data.get("authorships", []):
            author_info = {
                "name": authorship.get("author", {}).get("display_name", ""),
                "id": authorship.get("author", {}).get("id", ""),
                "orcid": authorship.get("author", {}).get("orcid"),
                "position": authorship.get("author_position", ""),
            }
            authorships.append(author_info)
            
            for inst in authorship.get("institutions", []):
                institutions.append({
                    "name": inst.get("display_name", ""),
                    "id": inst.get("id", ""),
                    "country": inst.get("country_code", ""),
                    "type": inst.get("type", ""),
                })
        
        return cls(
            id=data.get("id", ""),
            doi=data.get("doi"),
            title=data.get("title", ""),
            publication_year=data.get("publication_year"),
            publication_date=data.get("publication_date"),
            type=data.get("type", ""),
            cited_by_count=data.get("cited_by_count", 0),
            is_retracted=data.get("is_retracted", False),
            is_oa=data.get("open_access", {}).get("is_oa", False),
            concepts=data.get("concepts", []),
            authors=authorships,
            institutions=institutions,
            abstract=abstract,
            primary_location=data.get("primary_location"),
            raw_data=data,
        )


@dataclass
class OpenAlexInstitution:
    """An institution from OpenAlex."""
    id: str
    display_name: str
    country_code: str | None
    type: str | None
    works_count: int
    cited_by_count: int
    homepage_url: str | None
    associated_institutions: list[dict[str, Any]]
    raw_data: dict = field(default_factory=dict)
    
    @classmethod
    def from_api_response(cls, data: dict) -> "OpenAlexInstitution":
        return cls(
            id=data.get("id", ""),
            display_name=data.get("display_name", ""),
            country_code=data.get("country_code"),
            type=data.get("type"),
            works_count=data.get("works_count", 0),
            cited_by_count=data.get("cited_by_count", 0),
            homepage_url=data.get("homepage_url"),
            associated_institutions=data.get("associated_institutions", []),
            raw_data=data,
        )


class OpenAlexClient(BaseIngestionClient[OpenAlexAuthor | OpenAlexWork]):
    """
    Client for the OpenAlex API.
    
    OpenAlex is an open catalog of scholarly works, authors, venues,
    institutions, and concepts. It's a free alternative to proprietary
    academic databases.
    
    API Documentation: https://docs.openalex.org/
    """
    
    BASE_URL = "https://api.openalex.org"
    
    def __init__(
        self,
        mailto: str = "ojip@example.org",
        rate_limit_per_second: float = 10.0,
        timeout_seconds: float = 30.0,
    ):
        """
        Initialize OpenAlex client.
        
        Args:
            mailto: Email for polite pool access
            rate_limit_per_second: Max requests per second
            timeout_seconds: Request timeout
        """
        super().__init__(
            name="openalex",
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
        entity_type: str = "works",
        per_page: int = 25,
        page: int = 1,
        filter_params: dict[str, str] | None = None,
        sort: str | None = None,
    ) -> IngestionResult:
        """
        Search OpenAlex for entities.
        
        Args:
            query: Search query
            entity_type: Type of entity (works, authors, institutions, concepts)
            per_page: Results per page (max 200)
            page: Page number
            filter_params: OpenAlex filter parameters
            sort: Sort field and direction (e.g., "cited_by_count:desc")
            
        Returns:
            IngestionResult with list of entities
        """
        await self._rate_limit()
        
        start_time = datetime.utcnow()
        
        params = {
            "search": query,
            "per_page": min(per_page, 200),
            "page": page,
            "mailto": self.mailto,
        }
        
        if filter_params:
            params["filter"] = ",".join(f"{k}:{v}" for k, v in filter_params.items())
        
        if sort:
            params["sort"] = sort
        
        url = f"{self.BASE_URL}/{entity_type}"
        
        try:
            async with aiohttp.ClientSession(headers=self._headers) as session:
                async with session.get(
                    url,
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=self.timeout_seconds),
                ) as response:
                    if response.status == 429:
                        raise RateLimitError("openalex", retry_after=60.0)
                    
                    response.raise_for_status()
                    data = await response.json()
            
            results = data.get("results", [])
            
            # Parse based on entity type
            if entity_type == "authors":
                entities = [OpenAlexAuthor.from_api_response(r) for r in results]
            elif entity_type == "works":
                entities = [OpenAlexWork.from_api_response(r) for r in results]
            elif entity_type == "institutions":
                entities = [OpenAlexInstitution.from_api_response(r) for r in results]
            else:
                entities = results
            
            duration = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            metadata = IngestionMetadata(
                source_name="openalex",
                source_url=url,
                processing_duration_ms=duration,
            )
            
            return IngestionResult(
                success=True,
                data=entities,
                metadata=metadata,
            )
            
        except aiohttp.ClientError as e:
            logger.error(f"OpenAlex API error: {e}")
            raise IngestionError(str(e), source="openalex")
    
    async def fetch_author(self, author_id: str) -> IngestionResult:
        """
        Fetch a specific author by OpenAlex ID or ORCID.
        
        Args:
            author_id: OpenAlex author ID or ORCID
            
        Returns:
            IngestionResult with OpenAlexAuthor
        """
        await self._rate_limit()
        
        url = f"{self.BASE_URL}/authors/{author_id}"
        
        try:
            async with aiohttp.ClientSession(headers=self._headers) as session:
                async with session.get(
                    url,
                    params={"mailto": self.mailto},
                    timeout=aiohttp.ClientTimeout(total=self.timeout_seconds),
                ) as response:
                    response.raise_for_status()
                    data = await response.json()
            
            author = OpenAlexAuthor.from_api_response(data)
            
            metadata = IngestionMetadata(
                source_name="openalex",
                source_url=url,
            )
            
            return IngestionResult(
                success=True,
                data=author,
                metadata=metadata,
            )
            
        except aiohttp.ClientError as e:
            logger.error(f"OpenAlex author lookup error: {e}")
            raise IngestionError(str(e), source="openalex")
    
    async def search_experts(
        self,
        topic: str,
        min_works: int = 5,
        min_citations: int = 10,
        per_page: int = 50,
    ) -> IngestionResult:
        """
        Search for experts on a topic based on their research output.
        
        Args:
            topic: Research topic or concept
            min_works: Minimum number of works
            min_citations: Minimum citation count
            per_page: Number of results
            
        Returns:
            IngestionResult with list of OpenAlexAuthor objects
        """
        filter_params = {
            "works_count": f">{min_works}",
            "cited_by_count": f">{min_citations}",
        }
        
        return await self.fetch(
            query=topic,
            entity_type="authors",
            per_page=per_page,
            filter_params=filter_params,
            sort="cited_by_count:desc",
        )
    
    async def fetch_author_works(
        self,
        author_id: str,
        per_page: int = 100,
    ) -> IngestionResult:
        """
        Fetch all works by an author.
        
        Args:
            author_id: OpenAlex author ID
            per_page: Maximum works to return
            
        Returns:
            IngestionResult with list of OpenAlexWork objects
        """
        filter_params = {"author.id": author_id}
        
        return await self.fetch(
            query="",
            entity_type="works",
            per_page=per_page,
            filter_params=filter_params,
            sort="publication_date:desc",
        )
    
    async def stream(
        self,
        query: str,
        entity_type: str = "works",
        max_results: int = 1000,
        **kwargs,
    ) -> AsyncIterator[OpenAlexAuthor | OpenAlexWork]:
        """
        Stream entities from OpenAlex.
        
        Args:
            query: Search query
            entity_type: Type of entity
            max_results: Maximum total results
            **kwargs: Additional fetch parameters
            
        Yields:
            Entity objects
        """
        page = 1
        per_page = 200
        yielded = 0
        
        while yielded < max_results:
            result = await self.fetch(
                query=query,
                entity_type=entity_type,
                per_page=min(per_page, max_results - yielded),
                page=page,
                **kwargs,
            )
            
            if not result.success or not result.data:
                break
            
            for entity in result.data:
                yield entity
                yielded += 1
                if yielded >= max_results:
                    break
            
            if len(result.data) < per_page:
                break
            
            page += 1
    
    async def validate_connection(self) -> bool:
        """Test OpenAlex API connectivity."""
        try:
            async with aiohttp.ClientSession(headers=self._headers) as session:
                async with session.get(
                    f"{self.BASE_URL}/works",
                    params={"per_page": 1},
                    timeout=aiohttp.ClientTimeout(total=10.0),
                ) as response:
                    return response.status == 200
        except Exception as e:
            logger.warning(f"OpenAlex connection test failed: {e}")
            return False
