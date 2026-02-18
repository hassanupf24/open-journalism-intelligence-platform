"""Source Scout Pipeline - Data processing pipeline."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any
import asyncio
from loguru import logger

from core.ingestion import CrossrefClient, OpenAlexClient
from core.scoring import CredibilityScorer, RelevanceScorer
from core.nlp import OpenEmbeddings, EntityExtractor
from core.explainability import AuditTrail, AuditCategory
from agents.source_scout.schemas import (
    Source, SourceCredibility, TopicalRelevance, ExpertiseLevel,
    SourceSearchRequest, SourceSearchResult
)


class SourceScoutPipeline:
    """Processing pipeline for source discovery."""
    
    def __init__(self, config: dict = None):
        self.config = config or {}
        
        # Initialize clients
        api_config = self.config.get("api_config", {})
        self.crossref = CrossrefClient(**api_config.get("crossref", {}))
        self.openalex = OpenAlexClient(**api_config.get("openalex", {}))
        
        # Initialize scorers
        self.credibility_scorer = CredibilityScorer(
            weights=self.config.get("scoring_weights", {})
        )
        self.relevance_scorer = RelevanceScorer(
            weights=self.config.get("relevance_weights", {})
        )
        
        # Initialize audit trail
        self.audit = AuditTrail("source_scout")
    
    async def search_candidates(self, request: SourceSearchRequest) -> list[dict]:
        """Search for source candidates from all data sources."""
        start_time = datetime.utcnow()
        candidates = []
        
        # Search OpenAlex for experts
        try:
            result = await self.openalex.search_experts(
                topic=request.topic,
                min_works=request.min_publications,
                min_citations=request.min_citations,
                per_page=min(request.max_results * 2, 100),
            )
            
            for author in result.data:
                candidates.append({
                    "source": "openalex",
                    "id": author.id,
                    "name": author.display_name,
                    "orcid": author.orcid,
                    "works_count": author.works_count,
                    "citations": author.cited_by_count,
                    "h_index": author.h_index,
                    "affiliation": author.last_known_institution.get("display_name") if author.last_known_institution else None,
                    "concepts": [c.get("display_name", "") for c in author.concepts[:10]],
                    "raw": author.raw_data,
                })
        except Exception as e:
            logger.warning(f"OpenAlex search failed: {e}")
        
        duration = (datetime.utcnow() - start_time).total_seconds() * 1000
        self.audit.log(
            operation="search_candidates",
            category=AuditCategory.DATA_INGESTION,
            input_summary=f"Topic: {request.topic}",
            output_summary=f"Found {len(candidates)} candidates",
            duration_ms=duration,
        )
        
        return candidates
    
    def score_credibility(self, candidate: dict) -> SourceCredibility:
        """Score a candidate's credibility."""
        features = {
            "publication_count": candidate.get("works_count", 0),
            "h_index": candidate.get("h_index", 0) or 0,
            "total_citations": candidate.get("citations", 0),
            "recent_activity": 1.0 if candidate.get("works_count", 0) > 0 else 0.0,
        }
        
        evidence_links = {
            "publication_count": [f"https://api.openalex.org/authors/{candidate.get('id', '')}"],
        }
        
        result = self.credibility_scorer.score(
            entity_id=candidate.get("id", ""),
            entity_name=candidate.get("name", ""),
            features=features,
            evidence_links=evidence_links,
        )
        
        return SourceCredibility(
            overall_score=result.final_score,
            confidence=result.confidence,
            dimension_scores={d.value: s for d, s in result.dimension_scores.items()},
            feature_contributions=[fc.to_dict() for fc in result.feature_contributions],
            evidence_links=[url for urls in evidence_links.values() for url in urls],
            uncertainty_reasons=result.uncertainty_reasons,
        )
    
    def score_relevance(self, candidate: dict, topic: str) -> TopicalRelevance:
        """Score topical relevance."""
        concepts = candidate.get("concepts", [])
        concept_text = " ".join(concepts)
        
        # Simple keyword matching
        topic_words = set(topic.lower().split())
        matched = [c for c in concepts if any(w in c.lower() for w in topic_words)]
        
        # Calculate score
        keyword_score = len(matched) / max(len(concepts), 1)
        
        return TopicalRelevance(
            score=min(1.0, keyword_score * 1.5),
            matched_keywords=list(topic_words),
            matched_topics=matched,
            semantic_similarity=keyword_score,
            explanation=f"Matched {len(matched)} of {len(concepts)} expertise areas",
        )
    
    def determine_expertise_level(self, candidate: dict) -> ExpertiseLevel:
        """Determine expertise level based on metrics."""
        h_index = candidate.get("h_index", 0) or 0
        works = candidate.get("works_count", 0)
        
        if h_index >= 30 and works >= 50:
            return ExpertiseLevel.LEADING
        elif h_index >= 10 and works >= 20:
            return ExpertiseLevel.ESTABLISHED
        elif works >= 5:
            return ExpertiseLevel.EMERGING
        return ExpertiseLevel.UNKNOWN
    
    async def process(self, request: SourceSearchRequest) -> SourceSearchResult:
        """Execute the full pipeline."""
        start_time = datetime.utcnow()
        
        # Step 1: Search candidates
        candidates = await self.search_candidates(request)
        
        # Step 2: Score and rank
        sources = []
        for candidate in candidates:
            credibility = self.score_credibility(candidate)
            relevance = self.score_relevance(candidate, request.topic)
            
            source = Source(
                source_id=candidate.get("id", ""),
                name=candidate.get("name", ""),
                orcid=candidate.get("orcid"),
                current_affiliation=candidate.get("affiliation"),
                expertise_areas=candidate.get("concepts", [])[:5],
                expertise_level=self.determine_expertise_level(candidate),
                publication_count=candidate.get("works_count", 0),
                citation_count=candidate.get("citations", 0),
                h_index=candidate.get("h_index"),
                credibility=credibility,
                relevance=relevance,
                contact_info={},
                evidence_urls=credibility.evidence_links,
                raw_data=candidate.get("raw", {}),
            )
            sources.append(source)
        
        # Step 3: Sort by combined score
        sources.sort(key=lambda s: s.combined_score, reverse=True)
        sources = sources[:request.max_results]
        
        duration = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        return SourceSearchResult(
            request=request,
            sources=sources,
            total_candidates=len(candidates),
            processing_time_ms=duration,
            data_sources_used=["openalex"],
        )
