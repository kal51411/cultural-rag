"""
Semantic chunking engine for legal and socio-cultural documents.
Splits text into ~500-token chunks with ~75-token overlap while preserving
section references and structural boundaries.
"""
import os
from typing import List, Dict, Any
from .metadata import DocumentMetadata, ChunkMetadata
from .document_parser import ParsedSection


class DocumentChunk:
    def __init__(self, chunk_id: str, content: str, metadata: ChunkMetadata):
        self.chunk_id = chunk_id
        self.content = content
        self.metadata = metadata

    def __repr__(self):
        return f"<DocumentChunk id='{self.chunk_id}' chars={len(self.content)} ref='{self.metadata.section_ref}'>"


class ChunkingEngine:
    """Configurable chunker with token/character budgeting and section-awareness."""

    def __init__(
        self,
        target_chunk_chars: int = 1500,  # ~500 words/tokens
        overlap_chars: int = 225,        # ~75 words/tokens
    ):
        self.target_chunk_chars = int(os.getenv("CHUNK_SIZE", target_chunk_chars))
        self.overlap_chars = int(os.getenv("CHUNK_OVERLAP", overlap_chars))

    def chunk_document(
        self, doc_meta: DocumentMetadata, sections: List[ParsedSection]
    ) -> List[DocumentChunk]:
        """
        Chunks sections of a document while preserving section headings
        and context.
        """
        raw_chunks = []

        for sec in sections:
            # If section fits within target size, keep it unified
            if len(sec.content) <= self.target_chunk_chars:
                chunk_text = f"[{sec.heading}]\n{sec.content}"
                raw_chunks.append((chunk_text, sec.section_ref))
            else:
                # Split large section into overlapping windows on paragraph/sentence boundaries
                paragraphs = sec.content.split("\n\n")
                current_window = []
                current_len = 0

                for p in paragraphs:
                    p = p.strip()
                    if not p:
                        continue
                    p_len = len(p)

                    if current_len + p_len > self.target_chunk_chars and current_window:
                        window_text = "\n\n".join(current_window)
                        chunk_text = f"[{sec.heading}]\n{window_text}"
                        raw_chunks.append((chunk_text, sec.section_ref))

                        # Carry forward overlap
                        overlap_budget = self.overlap_chars
                        carried = []
                        carried_len = 0
                        for prev_p in reversed(current_window):
                            if carried_len + len(prev_p) <= overlap_budget:
                                carried.insert(0, prev_p)
                                carried_len += len(prev_p)
                            else:
                                break
                        current_window = carried
                        current_len = carried_len

                    current_window.append(p)
                    current_len += p_len

                if current_window:
                    window_text = "\n\n".join(current_window)
                    chunk_text = f"[{sec.heading}]\n{window_text}"
                    raw_chunks.append((chunk_text, sec.section_ref))

        total_chunks = len(raw_chunks)
        chunks = []

        for idx, (content, sec_ref) in enumerate(raw_chunks):
            chunk_id = f"{doc_meta.doc_id}_c{idx:04d}"
            meta = ChunkMetadata(
                chunk_id=chunk_id,
                doc_id=doc_meta.doc_id,
                chunk_index=idx,
                total_chunks=total_chunks,
                doc_title=doc_meta.title,
                category=doc_meta.category,
                source_url=doc_meta.url,
                section_ref=sec_ref,
                language=doc_meta.language,
                publication_date=doc_meta.publication_date,
                verification_status=doc_meta.verification_status.value,
                collection_name=doc_meta.collection.value,
            )
            chunks.append(DocumentChunk(chunk_id, content, meta))

        return chunks
