"""
Web Scraper

Generic web scraping utilities for open web content.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, AsyncIterator
from urllib.parse import urljoin, urlparse
import aiohttp
from bs4 import BeautifulSoup
import html2text
from loguru import logger

from core.ingestion.base import (
    BaseIngestionClient,
    IngestionResult,
    IngestionMetadata,
    IngestionError,
)


@dataclass
class WebPage:
    """A scraped web page."""
    url: str
    title: str
    text_content: str
    html_content: str
    links: list[str]
    images: list[str]
    meta_description: str | None
    meta_keywords: list[str]
    author: str | None
    published_date: datetime | None
    last_modified: datetime | None
    raw_html: str = ""
    
    @classmethod
    def from_html(cls, url: str, html: str) -> "WebPage":
        """Parse HTML into WebPage."""
        soup = BeautifulSoup(html, "lxml")
        
        # Extract title
        title = ""
        if soup.title:
            title = soup.title.string or ""
        
        # Convert HTML to text
        h2t = html2text.HTML2Text()
        h2t.ignore_links = False
        h2t.ignore_images = True
        text_content = h2t.handle(html)
        
        # Extract main content (try common content selectors)
        main_content = soup.find("main") or soup.find("article") or soup.find("body")
        html_content = str(main_content) if main_content else html
        
        # Extract links
        links = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.startswith(("http://", "https://")):
                links.append(href)
            elif href.startswith("/"):
                links.append(urljoin(url, href))
        
        # Extract images
        images = []
        for img in soup.find_all("img", src=True):
            src = img["src"]
            if src.startswith(("http://", "https://")):
                images.append(src)
            elif src.startswith("/"):
                images.append(urljoin(url, src))
        
        # Extract meta tags
        meta_description = None
        meta_keywords = []
        author = None
        
        for meta in soup.find_all("meta"):
            name = meta.get("name", "").lower()
            content = meta.get("content", "")
            
            if name == "description":
                meta_description = content
            elif name == "keywords":
                meta_keywords = [k.strip() for k in content.split(",")]
            elif name == "author":
                author = content
        
        # Try to extract published date
        published_date = None
        for meta in soup.find_all("meta"):
            prop = meta.get("property", "").lower()
            content = meta.get("content", "")
            
            if prop in ("article:published_time", "og:published_time"):
                try:
                    published_date = datetime.fromisoformat(content.replace("Z", "+00:00"))
                except ValueError:
                    pass
        
        return cls(
            url=url,
            title=title,
            text_content=text_content,
            html_content=html_content,
            links=links,
            images=images,
            meta_description=meta_description,
            meta_keywords=meta_keywords,
            author=author,
            published_date=published_date,
            last_modified=None,
            raw_html=html,
        )


class WebScraper(BaseIngestionClient[WebPage]):
    """
    Generic web scraper for open web content.
    
    Features:
    - Respects robots.txt
    - Rate limiting
    - Content extraction
    - Link following
    """
    
    def __init__(
        self,
        user_agent: str = "OJIP/1.0 (Journalism Research Bot)",
        rate_limit_per_second: float = 1.0,
        timeout_seconds: float = 30.0,
        respect_robots: bool = True,
    ):
        """
        Initialize web scraper.
        
        Args:
            user_agent: User agent string
            rate_limit_per_second: Max requests per second per domain
            timeout_seconds: Request timeout
            respect_robots: Whether to respect robots.txt
        """
        super().__init__(
            name="web_scraper",
            rate_limit_per_second=rate_limit_per_second,
            timeout_seconds=timeout_seconds,
        )
        self.user_agent = user_agent
        self.respect_robots = respect_robots
        self._robots_cache: dict[str, bool] = {}
        self._headers = {
            "User-Agent": user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
        }
    
    def _get_domain(self, url: str) -> str:
        """Extract domain from URL."""
        parsed = urlparse(url)
        return f"{parsed.scheme}://{parsed.netloc}"
    
    async def _check_robots(self, url: str) -> bool:
        """Check if URL is allowed by robots.txt."""
        if not self.respect_robots:
            return True
        
        domain = self._get_domain(url)
        
        if domain in self._robots_cache:
            return self._robots_cache[domain]
        
        robots_url = f"{domain}/robots.txt"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    robots_url,
                    timeout=aiohttp.ClientTimeout(total=10.0),
                ) as response:
                    if response.status != 200:
                        self._robots_cache[domain] = True
                        return True
                    
                    robots_text = await response.text()
                    
                    # Simple robots.txt parsing
                    # Check for disallow rules for our user agent or *
                    allowed = True
                    current_agent = None
                    
                    for line in robots_text.split("\n"):
                        line = line.strip().lower()
                        
                        if line.startswith("user-agent:"):
                            agent = line.split(":", 1)[1].strip()
                            if agent == "*" or "ojip" in agent:
                                current_agent = agent
                            else:
                                current_agent = None
                        
                        elif line.startswith("disallow:") and current_agent:
                            path = line.split(":", 1)[1].strip()
                            if path == "/" or urlparse(url).path.startswith(path):
                                allowed = False
                    
                    self._robots_cache[domain] = allowed
                    return allowed
                    
        except Exception as e:
            logger.warning(f"Failed to fetch robots.txt for {domain}: {e}")
            self._robots_cache[domain] = True
            return True
    
    async def fetch(self, query: str, **kwargs) -> IngestionResult:
        """
        Fetch a web page.
        
        Args:
            query: URL to fetch
            **kwargs: Additional parameters
            
        Returns:
            IngestionResult with WebPage object
        """
        url = query
        
        # Check robots.txt
        if not await self._check_robots(url):
            return IngestionResult(
                success=False,
                data=None,
                metadata=IngestionMetadata(
                    source_name="web",
                    source_url=url,
                ),
                errors=["Blocked by robots.txt"],
            )
        
        await self._rate_limit()
        
        start_time = datetime.utcnow()
        
        try:
            async with aiohttp.ClientSession(headers=self._headers) as session:
                async with session.get(
                    url,
                    timeout=aiohttp.ClientTimeout(total=self.timeout_seconds),
                    allow_redirects=True,
                ) as response:
                    response.raise_for_status()
                    
                    content_type = response.headers.get("Content-Type", "")
                    if "text/html" not in content_type:
                        return IngestionResult(
                            success=False,
                            data=None,
                            metadata=IngestionMetadata(
                                source_name="web",
                                source_url=url,
                            ),
                            errors=[f"Unsupported content type: {content_type}"],
                        )
                    
                    html = await response.text()
            
            page = WebPage.from_html(str(response.url), html)
            
            duration = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            metadata = IngestionMetadata(
                source_name="web",
                source_url=url,
                processing_duration_ms=duration,
                raw_size_bytes=len(html.encode()),
            )
            metadata.compute_hash(html.encode())
            
            return IngestionResult(
                success=True,
                data=page,
                metadata=metadata,
            )
            
        except aiohttp.ClientError as e:
            logger.error(f"Web scraping error for {url}: {e}")
            raise IngestionError(str(e), source="web")
    
    async def fetch_multiple(self, urls: list[str]) -> list[IngestionResult]:
        """
        Fetch multiple web pages.
        
        Args:
            urls: List of URLs to fetch
            
        Returns:
            List of IngestionResult objects
        """
        results = []
        for url in urls:
            try:
                result = await self.fetch(url)
                results.append(result)
            except IngestionError as e:
                results.append(IngestionResult(
                    success=False,
                    data=None,
                    metadata=IngestionMetadata(
                        source_name="web",
                        source_url=url,
                    ),
                    errors=[str(e)],
                ))
        return results
    
    async def crawl(
        self,
        start_url: str,
        max_pages: int = 10,
        max_depth: int = 2,
        same_domain_only: bool = True,
    ) -> AsyncIterator[WebPage]:
        """
        Crawl pages starting from a URL.
        
        Args:
            start_url: Starting URL
            max_pages: Maximum pages to crawl
            max_depth: Maximum link depth
            same_domain_only: Only follow links on same domain
            
        Yields:
            WebPage objects
        """
        visited: set[str] = set()
        to_visit: list[tuple[str, int]] = [(start_url, 0)]
        start_domain = self._get_domain(start_url)
        
        yielded = 0
        
        while to_visit and yielded < max_pages:
            url, depth = to_visit.pop(0)
            
            if url in visited:
                continue
            
            visited.add(url)
            
            try:
                result = await self.fetch(url)
                
                if result.success and result.data:
                    yield result.data
                    yielded += 1
                    
                    # Add links to queue
                    if depth < max_depth:
                        for link in result.data.links:
                            if link not in visited:
                                if same_domain_only:
                                    if self._get_domain(link) == start_domain:
                                        to_visit.append((link, depth + 1))
                                else:
                                    to_visit.append((link, depth + 1))
                                    
            except IngestionError as e:
                logger.warning(f"Failed to crawl {url}: {e}")
    
    async def stream(self, query: str, **kwargs) -> AsyncIterator[WebPage]:
        """Stream is implemented via crawl."""
        async for page in self.crawl(query, **kwargs):
            yield page
    
    async def validate_connection(self) -> bool:
        """Test web connectivity."""
        try:
            async with aiohttp.ClientSession(headers=self._headers) as session:
                async with session.get(
                    "https://example.com",
                    timeout=aiohttp.ClientTimeout(total=10.0),
                ) as response:
                    return response.status == 200
        except Exception:
            return False
