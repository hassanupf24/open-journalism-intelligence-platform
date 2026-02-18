"""Source Scout Agent - Main agent implementation."""

from pathlib import Path
from datetime import datetime
import yaml
from loguru import logger

from agents.source_scout.pipeline import SourceScoutPipeline
from agents.source_scout.schemas import SourceSearchRequest, SourceSearchResult, Source
from core.explainability import AuditTrail, ReasoningTrace, StepType


class SourceScoutAgent:
    """
    Source Scout Agent - Discover and vet credible sources.
    
    This agent helps journalists find expert sources using only
    open data from Crossref, OpenAlex, and other public APIs.
    All scores are transparent and fully decomposable.
    """
    
    def __init__(self, config_path: Path | str = None):
        """Initialize the Source Scout Agent."""
        self.config = self._load_config(config_path)
        self.pipeline = SourceScoutPipeline(self.config)
        self.audit = AuditTrail("source_scout")
        logger.info("Source Scout Agent initialized")
    
    def _load_config(self, config_path: Path | str = None) -> dict:
        """Load configuration from YAML."""
        if config_path is None:
            config_path = Path(__file__).parent / "config.yaml"
        
        path = Path(config_path)
        if path.exists():
            with open(path) as f:
                return yaml.safe_load(f) or {}
        return {}
    
    async def discover_sources(
        self,
        topic: str,
        expertise_domains: list[str] = None,
        max_results: int = 20,
        min_publications: int = 3,
        min_citations: int = 5,
    ) -> SourceSearchResult:
        """
        Discover sources for a topic.
        
        Args:
            topic: Research topic or beat
            expertise_domains: Specific expertise areas
            max_results: Maximum sources to return
            min_publications: Minimum publication count
            min_citations: Minimum citation count
            
        Returns:
            SourceSearchResult with ranked sources
        """
        trace = ReasoningTrace("discover_sources")
        
        trace.add_step(
            StepType.INPUT,
            f"Received request for topic: {topic}",
            inputs={"topic": topic, "max_results": max_results},
        )
        
        request = SourceSearchRequest(
            topic=topic,
            expertise_domains=expertise_domains or [],
            max_results=max_results,
            min_publications=min_publications,
            min_citations=min_citations,
        )
        
        trace.add_step(
            StepType.PROCESSING,
            "Executing source discovery pipeline",
        )
        
        result = await self.pipeline.process(request)
        
        trace.add_step(
            StepType.OUTPUT,
            f"Found {len(result.sources)} sources",
            outputs={"source_count": len(result.sources)},
        )
        
        logger.info(f"Discovered {len(result.sources)} sources for '{topic}'")
        return result
    
    async def get_source_details(self, source_id: str) -> Source | None:
        """Get detailed information about a specific source."""
        try:
            result = await self.pipeline.openalex.fetch_author(source_id)
            if result.success and result.data:
                author = result.data
                credibility = self.pipeline.score_credibility({
                    "id": author.id,
                    "name": author.display_name,
                    "works_count": author.works_count,
                    "citations": author.cited_by_count,
                    "h_index": author.h_index,
                    "concepts": [c.get("display_name") for c in author.concepts],
                })
                
                from agents.source_scout.schemas import TopicalRelevance, ExpertiseLevel
                
                return Source(
                    source_id=author.id,
                    name=author.display_name,
                    orcid=author.orcid,
                    current_affiliation=author.last_known_institution.get("display_name") if author.last_known_institution else None,
                    expertise_areas=[c.get("display_name", "") for c in author.concepts[:5]],
                    expertise_level=ExpertiseLevel.ESTABLISHED,
                    publication_count=author.works_count,
                    citation_count=author.cited_by_count,
                    h_index=author.h_index,
                    credibility=credibility,
                    relevance=TopicalRelevance(0.5, [], [], 0.5, "No topic specified"),
                    contact_info={},
                    evidence_urls=[f"https://openalex.org/authors/{author.id}"],
                )
        except Exception as e:
            logger.error(f"Failed to get source details: {e}")
        return None
    
    def explain_ranking(self, result: SourceSearchResult) -> str:
        """Generate explanation for a ranking."""
        lines = [
            "# Source Ranking Explanation",
            f"Query: {result.request.topic}",
            f"Total candidates: {result.total_candidates}",
            f"Results shown: {len(result.sources)}",
            "",
            "## Ranking Methodology",
            "Sources are ranked by combined score (60% credibility, 40% relevance).",
            "",
            "## Top Sources",
        ]
        
        for i, source in enumerate(result.sources[:5], 1):
            lines.append(f"\n### {i}. {source.name}")
            lines.append(f"Combined Score: {source.combined_score:.2f}")
            lines.append(source.credibility.get_explanation())
        
        return "\n".join(lines)
