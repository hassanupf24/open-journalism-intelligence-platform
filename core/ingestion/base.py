"""
Base Ingestion Client

Abstract base class for all data source connectors.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, AsyncIterator, Generic, TypeVar
import asyncio
import hashlib
from loguru import logger


@dataclass
class IngestionMetadata:
    """Metadata for ingested content."""
    source_name: str
    source_url: str
    ingestion_time: datetime = field(default_factory=datetime.utcnow)
    content_hash: str = ""
    raw_size_bytes: int = 0
    processing_duration_ms: float = 0.0
    
    def compute_hash(self, content: bytes) -> str:
        """Compute SHA-256 hash of content for deduplication."""
        self.content_hash = hashlib.sha256(content).hexdigest()
        return self.content_hash


@dataclass
class IngestionResult:
    """Result from an ingestion operation."""
    success: bool
    data: Any
    metadata: IngestionMetadata
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


T = TypeVar("T")


class BaseIngestionClient(ABC, Generic[T]):
    """
    Abstract base class for data source ingestion clients.
    
    All clients must implement deterministic, auditable data fetching
    with complete provenance tracking.
    """
    
    def __init__(
        self,
        name: str,
        rate_limit_per_second: float = 1.0,
        timeout_seconds: float = 30.0,
        max_retries: int = 3,
    ):
        self.name = name
        self.rate_limit_per_second = rate_limit_per_second
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self._last_request_time: float = 0.0
        self._request_count: int = 0
        
    async def _rate_limit(self) -> None:
        """Enforce rate limiting between requests."""
        current_time = asyncio.get_event_loop().time()
        elapsed = current_time - self._last_request_time
        min_interval = 1.0 / self.rate_limit_per_second
        
        if elapsed < min_interval:
            await asyncio.sleep(min_interval - elapsed)
        
        self._last_request_time = asyncio.get_event_loop().time()
        self._request_count += 1
    
    @abstractmethod
    async def fetch(self, query: str, **kwargs) -> IngestionResult:
        """
        Fetch data from the source.
        
        Args:
            query: Search query or identifier
            **kwargs: Source-specific parameters
            
        Returns:
            IngestionResult with data and metadata
        """
        pass
    
    @abstractmethod
    async def stream(self, query: str, **kwargs) -> AsyncIterator[T]:
        """
        Stream data from the source for large result sets.
        
        Args:
            query: Search query or identifier
            **kwargs: Source-specific parameters
            
        Yields:
            Individual data items
        """
        pass
    
    @abstractmethod
    async def validate_connection(self) -> bool:
        """Test that the data source is accessible."""
        pass
    
    def get_stats(self) -> dict[str, Any]:
        """Return ingestion statistics."""
        return {
            "name": self.name,
            "request_count": self._request_count,
            "rate_limit": self.rate_limit_per_second,
        }
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name={self.name!r})"


class IngestionError(Exception):
    """Base exception for ingestion errors."""
    
    def __init__(self, message: str, source: str, recoverable: bool = True):
        super().__init__(message)
        self.source = source
        self.recoverable = recoverable


class RateLimitError(IngestionError):
    """Raised when rate limits are exceeded."""
    
    def __init__(self, source: str, retry_after: float = 60.0):
        super().__init__(
            f"Rate limit exceeded for {source}. Retry after {retry_after}s",
            source=source,
            recoverable=True,
        )
        self.retry_after = retry_after


class SourceUnavailableError(IngestionError):
    """Raised when a data source is unavailable."""
    
    def __init__(self, source: str, status_code: int | None = None):
        super().__init__(
            f"Source {source} is unavailable (status: {status_code})",
            source=source,
            recoverable=True,
        )
        self.status_code = status_code
