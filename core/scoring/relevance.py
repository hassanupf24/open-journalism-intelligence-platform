"""
Relevance Scoring

Score topical relevance with transparent feature weights.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
import numpy as np


@dataclass
class RelevanceFeature:
    """A feature contributing to relevance score."""
    name: str
    value: float
    weight: float
    contribution: float
    explanation: str


@dataclass
class RelevanceScore:
    """
    Transparent relevance score.
    
    All contributions are decomposable.
    """
    query: str
    target_id: str
    target_text: str
    final_score: float
    features: list[RelevanceFeature]
    semantic_similarity: float
    keyword_overlap: float
    topical_alignment: float
    recency_factor: float
    computed_at: datetime = field(default_factory=datetime.utcnow)
    
    def get_explanation(self) -> str:
        """Generate explanation of relevance score."""
        lines = [
            f"Relevance Score: {self.final_score:.2f}",
            f"Query: '{self.query}'",
            "",
            "Components:",
            f"  Semantic Similarity: {self.semantic_similarity:.2f}",
            f"  Keyword Overlap: {self.keyword_overlap:.2f}",
            f"  Topical Alignment: {self.topical_alignment:.2f}",
            f"  Recency Factor: {self.recency_factor:.2f}",
            "",
            "Feature Contributions:",
        ]
        
        for f in sorted(self.features, key=lambda x: abs(x.contribution), reverse=True):
            lines.append(f"  {f.name}: {f.contribution:+.3f} - {f.explanation}")
        
        return "\n".join(lines)
    
    def to_dict(self) -> dict[str, Any]:
        return {
            "query": self.query,
            "target_id": self.target_id,
            "final_score": self.final_score,
            "semantic_similarity": self.semantic_similarity,
            "keyword_overlap": self.keyword_overlap,
            "topical_alignment": self.topical_alignment,
            "recency_factor": self.recency_factor,
            "features": [
                {
                    "name": f.name,
                    "value": f.value,
                    "weight": f.weight,
                    "contribution": f.contribution,
                    "explanation": f.explanation,
                }
                for f in self.features
            ],
        }


class RelevanceScorer:
    """
    Score relevance using transparent, linear combination.
    
    Combines:
    - Semantic similarity (embeddings)
    - Keyword overlap
    - Topic modeling alignment
    - Recency
    """
    
    DEFAULT_WEIGHTS = {
        "semantic_similarity": 0.35,
        "keyword_overlap": 0.25,
        "topical_alignment": 0.25,
        "recency": 0.10,
        "title_match": 0.05,
    }
    
    def __init__(
        self,
        weights: dict[str, float] | None = None,
        embedding_provider = None,
    ):
        """
        Initialize relevance scorer.
        
        Args:
            weights: Custom feature weights
            embedding_provider: Optional embedding provider
        """
        self.weights = weights or self.DEFAULT_WEIGHTS.copy()
        self.embedding_provider = embedding_provider
    
    def _compute_keyword_overlap(
        self,
        query: str,
        text: str,
    ) -> tuple[float, list[str]]:
        """
        Compute keyword overlap between query and text.
        
        Returns:
            Tuple of (overlap_score, matched_keywords)
        """
        # Simple tokenization
        query_words = set(query.lower().split())
        text_words = set(text.lower().split())
        
        # Remove common stopwords
        stopwords = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to',
            'for', 'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were',
            'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
        }
        
        query_words -= stopwords
        text_words -= stopwords
        
        if not query_words:
            return 0.0, []
        
        matched = query_words & text_words
        overlap = len(matched) / len(query_words)
        
        return overlap, list(matched)
    
    def _compute_semantic_similarity(
        self,
        query: str,
        text: str,
    ) -> float:
        """
        Compute semantic similarity using embeddings.
        """
        if self.embedding_provider is None:
            return 0.0
        
        return self.embedding_provider.similarity(query, text)
    
    def _compute_title_match(
        self,
        query: str,
        title: str,
    ) -> float:
        """Check if query terms appear in title."""
        query_terms = set(query.lower().split())
        title_lower = title.lower()
        
        matches = sum(1 for term in query_terms if term in title_lower)
        
        return matches / len(query_terms) if query_terms else 0.0
    
    def _compute_recency(
        self,
        pub_date: datetime | None,
        decay_days: int = 365,
    ) -> float:
        """
        Compute recency factor with exponential decay.
        
        Args:
            pub_date: Publication date
            decay_days: Half-life in days
            
        Returns:
            Recency factor 0-1
        """
        if pub_date is None:
            return 0.5  # Default for unknown dates
        
        age_days = (datetime.utcnow() - pub_date).days
        
        if age_days < 0:
            return 1.0  # Future dates treated as very recent
        
        # Exponential decay
        decay = 0.5 ** (age_days / decay_days)
        
        return decay
    
    def score(
        self,
        query: str,
        target_id: str,
        target_text: str,
        target_title: str = "",
        target_topics: list[str] | None = None,
        publication_date: datetime | None = None,
    ) -> RelevanceScore:
        """
        Score relevance of target to query.
        
        Args:
            query: Search query
            target_id: Target identifier
            target_text: Target text content
            target_title: Optional title
            target_topics: Optional topic labels
            publication_date: Optional publication date
            
        Returns:
            Decomposed RelevanceScore
        """
        features = []
        
        # Keyword overlap
        keyword_overlap, matched_keywords = self._compute_keyword_overlap(query, target_text)
        features.append(RelevanceFeature(
            name="keyword_overlap",
            value=keyword_overlap,
            weight=self.weights["keyword_overlap"],
            contribution=keyword_overlap * self.weights["keyword_overlap"],
            explanation=f"Matched terms: {', '.join(matched_keywords[:5])}..." if matched_keywords else "No keyword matches",
        ))
        
        # Semantic similarity
        semantic_sim = self._compute_semantic_similarity(query, target_text)
        features.append(RelevanceFeature(
            name="semantic_similarity",
            value=semantic_sim,
            weight=self.weights["semantic_similarity"],
            contribution=semantic_sim * self.weights["semantic_similarity"],
            explanation=f"Semantic match: {semantic_sim:.2f}",
        ))
        
        # Title match
        title_match = self._compute_title_match(query, target_title) if target_title else 0
        features.append(RelevanceFeature(
            name="title_match",
            value=title_match,
            weight=self.weights["title_match"],
            contribution=title_match * self.weights["title_match"],
            explanation=f"Title contains {title_match*100:.0f}% of query terms",
        ))
        
        # Topical alignment
        topical_alignment = 0.0
        if target_topics:
            query_lower = query.lower()
            matching_topics = [t for t in target_topics if t.lower() in query_lower or query_lower in t.lower()]
            topical_alignment = len(matching_topics) / len(target_topics) if target_topics else 0
        
        features.append(RelevanceFeature(
            name="topical_alignment",
            value=topical_alignment,
            weight=self.weights["topical_alignment"],
            contribution=topical_alignment * self.weights["topical_alignment"],
            explanation=f"Topic alignment: {topical_alignment:.2f}",
        ))
        
        # Recency
        recency = self._compute_recency(publication_date)
        features.append(RelevanceFeature(
            name="recency",
            value=recency,
            weight=self.weights["recency"],
            contribution=recency * self.weights["recency"],
            explanation=f"Recency factor: {recency:.2f}" + (
                f" (published {(datetime.utcnow() - publication_date).days} days ago)"
                if publication_date else ""
            ),
        ))
        
        # Calculate final score
        final_score = sum(f.contribution for f in features)
        
        return RelevanceScore(
            query=query,
            target_id=target_id,
            target_text=target_text[:500],  # Truncate for storage
            final_score=final_score,
            features=features,
            semantic_similarity=semantic_sim,
            keyword_overlap=keyword_overlap,
            topical_alignment=topical_alignment,
            recency_factor=recency,
        )
    
    def rank(
        self,
        query: str,
        targets: list[dict[str, Any]],
        top_k: int | None = None,
    ) -> list[RelevanceScore]:
        """
        Rank multiple targets by relevance.
        
        Args:
            query: Search query
            targets: List of target dicts with id, text, title, etc.
            top_k: Return only top K results
            
        Returns:
            Sorted list of RelevanceScore objects
        """
        scores = []
        
        for target in targets:
            score = self.score(
                query=query,
                target_id=target.get("id", ""),
                target_text=target.get("text", ""),
                target_title=target.get("title", ""),
                target_topics=target.get("topics"),
                publication_date=target.get("publication_date"),
            )
            scores.append(score)
        
        # Sort by final score
        scores.sort(key=lambda s: s.final_score, reverse=True)
        
        if top_k:
            return scores[:top_k]
        
        return scores
