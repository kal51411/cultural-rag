"""
Multilingual Text Embedding Adapter.

Provides semantic embedding generation for Indian languages and English.
Default model: sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2.
Preloads model once on initialization so it is never re-initialized per document.
"""

from __future__ import annotations

import hashlib
import logging
from typing import List, Optional, Union
import numpy as np

logger = logging.getLogger("cultural_rag.retrieval.embeddings")


class EmbeddingEngine:
    """
    Multilingual embedding generator with singleton model caching and SHA-256 caching.
    """
    _shared_model = None
    _shared_dimension = 384

    def __init__(
        self,
        model_name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        dimension: int = 384,
        cache_enabled: bool = True
    ) -> None:
        self.model_name = model_name
        self.dimension = dimension
        self.cache_enabled = cache_enabled
        self._memory_cache: dict[str, list[float]] = {}
        self._use_fallback: bool = False

    def _load_model(self) -> None:
        if EmbeddingEngine._shared_model is not None:
            self.dimension = EmbeddingEngine._shared_dimension
            return

        if self._use_fallback:
            return

        try:
            from sentence_transformers import SentenceTransformer
            logger.info("Loading SentenceTransformer model: %s", self.model_name)
            EmbeddingEngine._shared_model = SentenceTransformer(self.model_name)
            EmbeddingEngine._shared_dimension = EmbeddingEngine._shared_model.get_sentence_embedding_dimension()
            self.dimension = EmbeddingEngine._shared_dimension
            logger.info("Model loaded successfully. Dimension: %d", self.dimension)
        except Exception as exc:
            logger.warning(
                "Could not load SentenceTransformer (%s). Utilizing resilient deterministic embedding generator.",
                exc
            )
            self._use_fallback = True

    def _hash_text(self, text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def _generate_fallback_embedding(self, text: str) -> list[float]:
        vec = np.zeros(self.dimension, dtype=np.float32)
        words = text.lower().split()
        tokens = list(words)
        for w in words:
            if len(w) >= 3:
                tokens.extend([w[i:i+3] for i in range(len(w) - 2)])
        if not tokens:
            tokens = ["<empty>"]

        for token in tokens:
            h = int(hashlib.md5(token.encode("utf-8")).hexdigest(), 16)
            idx = h % self.dimension
            sign = 1.0 if ((h >> 8) & 1) == 0 else -1.0
            vec[idx] += sign

        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec.tolist()

    def embed_query(self, query: str) -> list[float]:
        res = self.embed_documents([query])
        return res[0]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []

        embeddings: list[Optional[list[float]]] = [None] * len(texts)
        uncached_indices: list[int] = []
        uncached_texts: list[str] = []

        if self.cache_enabled:
            for i, text in enumerate(texts):
                thash = self._hash_text(text)
                if thash in self._memory_cache:
                    embeddings[i] = self._memory_cache[thash]
                else:
                    uncached_indices.append(i)
                    uncached_texts.append(text)
        else:
            uncached_indices = list(range(len(texts)))
            uncached_texts = texts

        if uncached_texts:
            self._load_model()
            if EmbeddingEngine._shared_model is not None and not self._use_fallback:
                try:
                    raw_vecs = EmbeddingEngine._shared_model.encode(
                        uncached_texts,
                        show_progress_bar=False,
                        normalize_embeddings=True
                    )
                    new_embeddings = [v.tolist() for v in raw_vecs]
                except Exception as e:
                    logger.warning("Inference error in SentenceTransformer: %s. Reverting to fallback.", e)
                    new_embeddings = [self._generate_fallback_embedding(t) for t in uncached_texts]
            else:
                new_embeddings = [self._generate_fallback_embedding(t) for t in uncached_texts]

            for orig_idx, emb in zip(uncached_indices, new_embeddings):
                embeddings[orig_idx] = emb
                if self.cache_enabled:
                    self._memory_cache[self._hash_text(texts[orig_idx])] = emb

        return [e for e in embeddings if e is not None]


# Compatibility alias
MultilingualEmbeddingAdapter = EmbeddingEngine
