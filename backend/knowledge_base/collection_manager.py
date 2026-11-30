"""
ChromaDB Collection Manager for Cultural-RAG Knowledge Base.

Manages 3 distinct persistent collections:
  - legal_constitutional (Collection A)
  - socio_cultural (Collection B)
  - responsible_ai (Collection C)

Provides resilient fallback to in-memory JSON/cosine vector storage if ChromaDB package
is not installed or during testing environments.
"""

from __future__ import annotations

import json
import logging
import os
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import numpy as np

from backend.knowledge_base.metadata import ChunkMetadata, CollectionName

logger = logging.getLogger("cultural_rag.knowledge_base.collection_manager")


class ChromaCollectionManager:
    """
    Manages vector storage and semantic querying across the three authoritative collections.
    Supports persistent ChromaDB storage or resilient fallback vector indexing.
    """

    def __init__(self, persist_dir: str = "data/knowledge_base/chroma_db") -> None:
        self.persist_dir = Path(persist_dir)
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self._client = None
        self._collections: dict[str, Any] = {}
        self._fallback_mode: bool = False
        self._fallback_store: dict[str, list[dict[str, Any]]] = {
            c.value: [] for c in CollectionName
        }
        self._init_client()

    def _init_client(self) -> None:
        try:
            import chromadb
            from chromadb.config import Settings
            self._client = chromadb.PersistentClient(
                path=str(self.persist_dir),
                settings=Settings(anonymized_telemetry=False, allow_reset=True)
            )
            for col in CollectionName:
                self._collections[col.value] = self._client.get_or_create_collection(
                    name=col.value,
                    metadata={"description": f"Cultural-RAG {col.value} collection"}
                )
            logger.info("ChromaDB PersistentClient initialized successfully at %s", self.persist_dir)
        except Exception as exc:
            logger.warning("ChromaDB not available or failed (%s). Using persistent JSON vector store.", exc)
            self._fallback_mode = True
            self._load_fallback_store()

    def _fallback_file(self) -> Path:
        return self.persist_dir / "fallback_vector_store.json"

    def _load_fallback_store(self) -> None:
        f = self._fallback_file()
        if f.exists():
            try:
                with open(f, "r", encoding="utf-8") as fp:
                    self._fallback_store = json.load(fp)
            except Exception as e:
                logger.error("Error loading fallback vector store: %s", e)

    def _save_fallback_store(self) -> None:
        f = self._fallback_file()
        with open(f, "w", encoding="utf-8") as fp:
            json.dump(self._fallback_store, fp, ensure_ascii=False)

    def delete_document(self, collection_name: Union[CollectionName, str], doc_id: str) -> None:
        """Delete all chunks belonging to a document from a collection."""
        c_val = collection_name.value if isinstance(collection_name, CollectionName) else str(collection_name)
        if not self._fallback_mode and self._client is not None:
            col = self._collections.get(c_val)
            if col:
                try:
                    col.delete(where={"doc_id": doc_id})
                except Exception as e:
                    logger.debug("Chroma delete exception (safe to ignore if empty): %s", e)
        else:
            items = self._fallback_store.get(c_val, [])
            filtered = [item for item in items if item.get("metadata", {}).get("doc_id") != doc_id]
            self._fallback_store[c_val] = filtered
            self._save_fallback_store()

    def add_chunks(
        self,
        collection_name: Union[CollectionName, str],
        chunks: list[Any]
    ) -> int:
        """
        Add chunks (DocumentChunk objects or (content, metadata, embedding) tuples) to the specified collection.
        """
        if not chunks:
            return 0

        c_val = collection_name.value if isinstance(collection_name, CollectionName) else str(collection_name)
        
        # Determine format of chunks
        ids = []
        documents = []
        metadatas = []
        embeddings = []

        from backend.retrieval.embeddings import EmbeddingEngine
        emb_engine = EmbeddingEngine()

        for chunk in chunks:
            if hasattr(chunk, "chunk_id"):
                # DocumentChunk instance
                ids.append(chunk.chunk_id)
                documents.append(chunk.content)
                meta_dict = chunk.metadata.to_dict() if hasattr(chunk.metadata, "to_dict") else dict(chunk.metadata)
                metadatas.append(meta_dict)
                embeddings.append(emb_engine.embed_query(chunk.content))
            elif isinstance(chunk, (list, tuple)) and len(chunk) == 3:
                documents.append(chunk[0])
                meta_dict = chunk[1].to_dict() if hasattr(chunk[1], "to_dict") else dict(chunk[1])
                ids.append(meta_dict.get("chunk_id", str(len(ids))))
                metadatas.append(meta_dict)
                embeddings.append(chunk[2])

        if not self._fallback_mode and self._client is not None:
            col = self._collections.get(c_val)
            if col:
                col.upsert(
                    ids=ids,
                    documents=documents,
                    metadatas=metadatas,
                    embeddings=embeddings
                )
        else:
            existing = {item["id"]: item for item in self._fallback_store.get(c_val, [])}
            for i, d, m, e in zip(ids, documents, metadatas, embeddings):
                existing[i] = {"id": i, "document": d, "metadata": m, "embedding": e}
            self._fallback_store[c_val] = list(existing.values())
            self._save_fallback_store()

        return len(chunks)

    def query(
        self,
        collection_name: Union[CollectionName, str],
        query_embedding: list[float],
        top_k: int = 3,
        threshold: float = 0.35,
        filters: Optional[dict[str, Any]] = None
    ) -> list[dict[str, Any]]:
        """
        Query a single collection using cosine semantic similarity.
        """
        c_val = collection_name.value if isinstance(collection_name, CollectionName) else str(collection_name)
        results: list[dict[str, Any]] = []

        if not self._fallback_mode and self._client is not None:
            col = self._collections.get(c_val)
            if not col:
                return []
            query_kwargs: dict[str, Any] = {
                "query_embeddings": [query_embedding],
                "n_results": top_k,
                "include": ["documents", "metadatas", "distances"]
            }
            if filters:
                query_kwargs["where"] = filters

            res = col.query(**query_kwargs)
            if res and res["documents"] and res["documents"][0]:
                for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
                    similarity = max(0.0, 1.0 - (dist if dist is not None else 1.0))
                    if similarity >= threshold:
                        results.append({
                            "content": doc,
                            "metadata": meta,
                            "similarity": similarity,
                            "collection": c_val
                        })
        else:
            items = self._fallback_store.get(c_val, [])
            if not items:
                return []
            
            q_vec = np.array(query_embedding, dtype=np.float32)
            q_norm = np.linalg.norm(q_vec)
            if q_norm > 0:
                q_vec = q_vec / q_norm

            scored = []
            for item in items:
                if filters:
                    match = True
                    for k, v in filters.items():
                        if item["metadata"].get(k) != v:
                            match = False
                            break
                    if not match:
                        continue

                d_vec = np.array(item["embedding"], dtype=np.float32)
                d_norm = np.linalg.norm(d_vec)
                if d_norm > 0:
                    d_vec = d_vec / d_norm
                sim = float(np.dot(q_vec, d_vec))
                if sim >= threshold:
                    scored.append({
                        "content": item["document"],
                        "metadata": item["metadata"],
                        "similarity": sim,
                        "collection": c_val
                    })

            scored.sort(key=lambda x: x["similarity"], reverse=True)
            results = scored[:top_k]

        return results

    def get_stats(self) -> dict[str, Any]:
        """Return counts and health of each collection."""
        stats = {}
        for col in CollectionName:
            c_val = col.value
            if not self._fallback_mode and self._client is not None:
                stats[c_val] = {
                    "count": self._collections[c_val].count() if c_val in self._collections else 0,
                    "status": "active_chromadb"
                }
            else:
                stats[c_val] = {
                    "count": len(self._fallback_store.get(c_val, [])),
                    "status": "active_fallback"
                }
        return stats

    def reset_all(self) -> None:
        """Reset all collections."""
        if not self._fallback_mode and self._client is not None:
            self._client.reset()
            self._collections = {}
            for col in CollectionName:
                self._collections[col.value] = self._client.get_or_create_collection(name=col.value)
        else:
            self._fallback_store = {c.value: [] for c in CollectionName}
            self._save_fallback_store()

    def reset(self) -> None:
        self.reset_all()
