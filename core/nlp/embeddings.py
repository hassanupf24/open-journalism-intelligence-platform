"""
Open Embeddings

Text embeddings using open-source models only.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
import numpy as np
from loguru import logger


@dataclass
class EmbeddingResult:
    """Result of embedding computation."""
    embedding: np.ndarray
    text: str
    model_name: str
    dimensions: int
    processing_time_ms: float
    metadata: dict[str, Any] = field(default_factory=dict)


class EmbeddingProvider(ABC):
    """Abstract base class for embedding providers."""
    
    @abstractmethod
    def embed(self, text: str) -> EmbeddingResult:
        """Embed a single text."""
        pass
    
    @abstractmethod
    def embed_batch(self, texts: list[str]) -> list[EmbeddingResult]:
        """Embed multiple texts."""
        pass
    
    @abstractmethod
    def similarity(self, text1: str, text2: str) -> float:
        """Compute cosine similarity between two texts."""
        pass
    
    @property
    @abstractmethod
    def dimensions(self) -> int:
        """Number of embedding dimensions."""
        pass


class OpenEmbeddings(EmbeddingProvider):
    """
    Open-source text embeddings.
    
    Uses sentence-transformers for local embedding computation.
    No API calls, all processing is local.
    """
    
    # Available open-source models
    AVAILABLE_MODELS = {
        "all-MiniLM-L6-v2": {
            "dimensions": 384,
            "description": "Fast, good quality",
        },
        "all-mpnet-base-v2": {
            "dimensions": 768,
            "description": "Higher quality, slower",
        },
        "paraphrase-MiniLM-L6-v2": {
            "dimensions": 384,
            "description": "Good for paraphrase detection",
        },
        "multi-qa-MiniLM-L6-cos-v1": {
            "dimensions": 384,
            "description": "Optimized for Q&A",
        },
    }
    
    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        device: str = "cpu",
        normalize: bool = True,
    ):
        """
        Initialize open embeddings.
        
        Args:
            model_name: Name of sentence-transformer model
            device: Device to run on (cpu, cuda)
            normalize: Whether to normalize embeddings
        """
        self.model_name = model_name
        self.device = device
        self.normalize = normalize
        self._model = None
        self._dimensions = self.AVAILABLE_MODELS.get(
            model_name, {"dimensions": 384}
        )["dimensions"]
    
    def _load_model(self) -> None:
        """Lazy load the model."""
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._model = SentenceTransformer(
                    self.model_name,
                    device=self.device,
                )
                logger.info(f"Loaded embedding model: {self.model_name}")
            except Exception as e:
                logger.error(f"Failed to load model: {e}")
                raise
    
    @property
    def dimensions(self) -> int:
        """Number of embedding dimensions."""
        return self._dimensions
    
    def embed(self, text: str) -> EmbeddingResult:
        """
        Embed a single text.
        
        Args:
            text: Text to embed
            
        Returns:
            EmbeddingResult with embedding vector
        """
        self._load_model()
        
        start_time = datetime.utcnow()
        
        embedding = self._model.encode(
            text,
            normalize_embeddings=self.normalize,
            convert_to_numpy=True,
        )
        
        processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        return EmbeddingResult(
            embedding=embedding,
            text=text,
            model_name=self.model_name,
            dimensions=len(embedding),
            processing_time_ms=processing_time,
        )
    
    def embed_batch(
        self,
        texts: list[str],
        batch_size: int = 32,
        show_progress: bool = False,
    ) -> list[EmbeddingResult]:
        """
        Embed multiple texts efficiently.
        
        Args:
            texts: Texts to embed
            batch_size: Batch size for encoding
            show_progress: Show progress bar
            
        Returns:
            List of EmbeddingResult objects
        """
        self._load_model()
        
        start_time = datetime.utcnow()
        
        embeddings = self._model.encode(
            texts,
            normalize_embeddings=self.normalize,
            convert_to_numpy=True,
            batch_size=batch_size,
            show_progress_bar=show_progress,
        )
        
        total_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        time_per_text = total_time / len(texts) if texts else 0
        
        results = []
        for i, (text, embedding) in enumerate(zip(texts, embeddings)):
            results.append(EmbeddingResult(
                embedding=embedding,
                text=text,
                model_name=self.model_name,
                dimensions=len(embedding),
                processing_time_ms=time_per_text,
            ))
        
        return results
    
    def similarity(self, text1: str, text2: str) -> float:
        """
        Compute cosine similarity between two texts.
        
        Args:
            text1: First text
            text2: Second text
            
        Returns:
            Cosine similarity score (0-1)
        """
        results = self.embed_batch([text1, text2])
        
        emb1 = results[0].embedding
        emb2 = results[1].embedding
        
        # Cosine similarity
        dot_product = np.dot(emb1, emb2)
        norm1 = np.linalg.norm(emb1)
        norm2 = np.linalg.norm(emb2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return float(dot_product / (norm1 * norm2))
    
    def find_similar(
        self,
        query: str,
        candidates: list[str],
        top_k: int = 5,
    ) -> list[tuple[str, float]]:
        """
        Find most similar texts to a query.
        
        Args:
            query: Query text
            candidates: Candidate texts to compare
            top_k: Number of results to return
            
        Returns:
            List of (text, similarity) tuples
        """
        if not candidates:
            return []
        
        all_texts = [query] + candidates
        results = self.embed_batch(all_texts)
        
        query_embedding = results[0].embedding
        candidate_embeddings = [r.embedding for r in results[1:]]
        
        similarities = []
        for i, emb in enumerate(candidate_embeddings):
            sim = float(np.dot(query_embedding, emb))
            similarities.append((candidates[i], sim))
        
        # Sort by similarity
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        return similarities[:top_k]


class TFIDFEmbeddings(EmbeddingProvider):
    """
    TF-IDF based embeddings.
    
    Lightweight alternative when neural embeddings aren't needed.
    """
    
    def __init__(self, max_features: int = 5000):
        """
        Initialize TF-IDF embeddings.
        
        Args:
            max_features: Maximum vocabulary size
        """
        self.max_features = max_features
        self._vectorizer = None
        self._fitted = False
    
    def _init_vectorizer(self) -> None:
        """Initialize the vectorizer."""
        if self._vectorizer is None:
            from sklearn.feature_extraction.text import TfidfVectorizer
            self._vectorizer = TfidfVectorizer(
                max_features=self.max_features,
                stop_words="english",
                ngram_range=(1, 2),
            )
    
    def fit(self, texts: list[str]) -> None:
        """
        Fit the vectorizer on a corpus.
        
        Args:
            texts: Training texts
        """
        self._init_vectorizer()
        self._vectorizer.fit(texts)
        self._fitted = True
    
    @property
    def dimensions(self) -> int:
        """Number of embedding dimensions."""
        if self._fitted:
            return len(self._vectorizer.vocabulary_)
        return self.max_features
    
    def embed(self, text: str) -> EmbeddingResult:
        """Embed a single text."""
        if not self._fitted:
            # Fit on single text (not ideal, but functional)
            self.fit([text])
        
        start_time = datetime.utcnow()
        
        embedding = self._vectorizer.transform([text]).toarray()[0]
        
        processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        return EmbeddingResult(
            embedding=embedding,
            text=text,
            model_name="tfidf",
            dimensions=len(embedding),
            processing_time_ms=processing_time,
        )
    
    def embed_batch(self, texts: list[str]) -> list[EmbeddingResult]:
        """Embed multiple texts."""
        if not self._fitted:
            self.fit(texts)
        
        start_time = datetime.utcnow()
        
        embeddings = self._vectorizer.transform(texts).toarray()
        
        total_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        time_per_text = total_time / len(texts) if texts else 0
        
        results = []
        for text, embedding in zip(texts, embeddings):
            results.append(EmbeddingResult(
                embedding=embedding,
                text=text,
                model_name="tfidf",
                dimensions=len(embedding),
                processing_time_ms=time_per_text,
            ))
        
        return results
    
    def similarity(self, text1: str, text2: str) -> float:
        """Compute cosine similarity."""
        results = self.embed_batch([text1, text2])
        
        emb1 = results[0].embedding
        emb2 = results[1].embedding
        
        dot_product = np.dot(emb1, emb2)
        norm1 = np.linalg.norm(emb1)
        norm2 = np.linalg.norm(emb2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return float(dot_product / (norm1 * norm2))
