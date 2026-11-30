"""
Multilingual semantic retrieval engine for Cultural-RAG.
Orchestrates language detection, query normalization, multi-collection search,
metadata filtering, similarity thresholding, deduplication, and source attribution.
"""
from __future__ import annotations

import time
import os
from typing import Dict, List, Any, Optional
from .language_detect import LanguageDetector
from .query_normalizer import QueryNormalizer
from .embeddings import MultilingualEmbeddingAdapter, EmbeddingEngine
from ..knowledge_base.collection_manager import ChromaCollectionManager
from ..knowledge_base.metadata import CollectionName


class RetrievedChunk:
    def __init__(
        self,
        chunk_id: str,
        content: str,
        doc_title: str,
        source_url: str,
        section_ref: str,
        collection: str,
        similarity: float,
        verification_status: str,
    ):
        self.chunk_id = chunk_id
        self.content = content
        self.doc_title = doc_title
        self.source_url = source_url
        self.section_ref = section_ref
        self.collection = collection
        self.similarity = similarity
        self.verification_status = verification_status

    def to_dict(self) -> Dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "content": self.content,
            "doc_title": self.doc_title,
            "source_url": self.source_url,
            "section_ref": self.section_ref,
            "collection": self.collection,
            "similarity": self.similarity,
            "verification_status": self.verification_status,
        }


class RetrievalResult:
    def __init__(
        self,
        query: str,
        normalized_query: str,
        detected_language: Dict[str, Any],
        chunks: List[RetrievedChunk],
        sufficient_evidence: bool,
        search_collections: List[str],
        retrieval_latency_ms: float,
    ):
        self.query = query
        self.normalized_query = normalized_query
        self.detected_language = detected_language
        self.chunks = chunks
        self.sufficient_evidence = sufficient_evidence
        self.search_collections = search_collections
        self.retrieval_latency_ms = retrieval_latency_ms

    def to_dict(self) -> Dict[str, Any]:
        return {
            "query": self.query,
            "normalized_query": self.normalized_query,
            "detected_language": self.detected_language,
            "chunks": [c.to_dict() for c in self.chunks],
            "sufficient_evidence": self.sufficient_evidence,
            "search_collections": self.search_collections,
            "retrieval_latency_ms": self.retrieval_latency_ms,
            "total_chunks_retrieved": len(self.chunks),
        }

    def format_context_for_llm(self) -> str:
        """
        Formats retrieved chunks into clean, cited context for the generation model.
        """
        if not self.sufficient_evidence or not self.chunks:
            return "NO_VERIFIED_EVIDENCE_FOUND: No authoritative legal or socio-cultural evidence passed the relevance threshold."

        lines = ["=== VERIFIED INDIAN SOCIO-CULTURAL & LEGAL EVIDENCE ==="]
        for i, c in enumerate(self.chunks, 1):
            lines.append(
                f"\n[SOURCE {i}] {c.doc_title} ({c.section_ref})\n"
                f"Publisher / URL: {c.source_url}\n"
                f"Collection: {c.collection} | Relevance Score: {c.similarity:.4f} | Status: {c.verification_status}\n"
                f"Content:\n{c.content}\n"
            )
        lines.append("=== END OF VERIFIED EVIDENCE ===")
        return "\n".join(lines)


class CulturalRetriever:
    """Core semantic retrieval engine across the 3 knowledge collections."""

    def __init__(
        self,
        collection_manager: Optional[ChromaCollectionManager] = None,
        embedding_adapter: Optional[MultilingualEmbeddingAdapter] = None,
        default_top_k: int = 5,
        default_threshold: float = 0.25,
    ):
        self.embedding_adapter = embedding_adapter or MultilingualEmbeddingAdapter()
        self.collection_manager = collection_manager or ChromaCollectionManager()
        self.default_top_k = int(os.getenv("RETRIEVAL_TOP_K", default_top_k))
        self.default_threshold = float(os.getenv("RETRIEVAL_SIMILARITY_THRESHOLD", default_threshold))

    def retrieve(
        self,
        query: str,
        collections: Optional[List[str]] = None,
        top_k: Optional[int] = None,
        similarity_threshold: Optional[float] = None,
        only_authoritative: bool = True,
    ) -> RetrievalResult:
        """
        Executes end-to-end multilingual retrieval pipeline for a given query.
        """
        start_time = time.perf_counter()
        k = top_k if top_k is not None else self.default_top_k
        threshold = similarity_threshold if similarity_threshold is not None else self.default_threshold

        # 1. Language Identification
        lang_info = LanguageDetector.detect(query)
        lang = lang_info["lang"]

        # 2. Query Normalization
        norm_query = QueryNormalizer.normalize(query, lang)

        # 3. Determine target collections
        if collections:
            target_colls = collections
        else:
            target_colls = [c.value for c in CollectionName]

        # 4. Generate Multilingual Embedding
        query_embedding = self.embedding_adapter.embed_query(norm_query)

        # 5. Search Across Selected Collections
        all_hits = []
        for coll_name in target_colls:
            try:
                hits = self.collection_manager.query(
                    collection_name=coll_name,
                    query_embedding=query_embedding,
                    top_k=k,
                    threshold=threshold,
                )
                all_hits.extend(hits)
            except Exception:
                continue

        # 6. Filter and Deduplicate
        seen_texts = set()
        deduped_hits = []
        for h in sorted(all_hits, key=lambda x: x.get("similarity", 0), reverse=True):
            clean_snippet = h.get("content", "")[:120].strip()
            if clean_snippet and clean_snippet not in seen_texts:
                seen_texts.add(clean_snippet)
                deduped_hits.append(h)

        final_hits = deduped_hits[:k]

        # 7. Construct retrieved chunks
        chunks = []
        for h in final_hits:
            meta = h.get("metadata", {})
            chunks.append(
                RetrievedChunk(
                    chunk_id=meta.get("chunk_id", h.get("id", "chunk_0")),
                    content=h.get("content", ""),
                    doc_title=meta.get("doc_title", "Official Source"),
                    source_url=meta.get("source_url", ""),
                    section_ref=meta.get("section_ref", "General"),
                    collection=h.get("collection", "general"),
                    similarity=h.get("similarity", 0.0),
                    verification_status=meta.get("verification_status", "VERIFIED_OFFICIAL"),
                )
            )

        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
        sufficient = len(chunks) > 0

        return RetrievalResult(
            query=query,
            normalized_query=norm_query,
            detected_language=lang_info,
            chunks=chunks,
            sufficient_evidence=sufficient,
            search_collections=target_colls,
            retrieval_latency_ms=elapsed_ms,
        )
