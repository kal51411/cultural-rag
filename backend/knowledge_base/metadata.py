"""
Metadata models and schemas for the Cultural-RAG Knowledge Base.
"""
from enum import Enum
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class VerificationStatus(str, Enum):
    VERIFIED_OFFICIAL = "VERIFIED_OFFICIAL"
    VERIFIED_PEER_REVIEWED = "VERIFIED_PEER_REVIEWED"
    SECONDARY_SOURCE = "SECONDARY_SOURCE"
    UNVERIFIED = "UNVERIFIED"

    @property
    def is_authoritative(self) -> bool:
        """Only official or peer-reviewed sources are eligible for authoritative grounding."""
        return self in (
            VerificationStatus.VERIFIED_OFFICIAL,
            VerificationStatus.VERIFIED_PEER_REVIEWED,
        )


class CollectionName(str, Enum):
    INDIAN_LEGAL_CONSTITUTIONAL = "indian_legal_constitutional"
    INDIAN_SOCIO_CULTURAL = "indian_socio_cultural"
    RESPONSIBLE_AI_FAIRNESS = "responsible_ai_fairness"


class DocumentMetadata(BaseModel):
    doc_id: str
    title: str
    publisher: str
    url: str
    publication_date: str
    retrieval_date: str
    language: str = "en"
    category: str
    section_ref: str = "General"
    verification_status: VerificationStatus
    version: str = "1.0"
    file_hash: str
    file_path: str
    collection: CollectionName

    def to_dict(self) -> Dict[str, Any]:
        return {
            "doc_id": self.doc_id,
            "title": self.title,
            "publisher": self.publisher,
            "url": self.url,
            "publication_date": self.publication_date,
            "retrieval_date": self.retrieval_date,
            "language": self.language,
            "category": self.category,
            "section_ref": self.section_ref,
            "verification_status": self.verification_status.value,
            "version": self.version,
            "file_hash": self.file_hash,
            "file_path": self.file_path,
            "collection": self.collection.value,
        }


class ChunkMetadata(BaseModel):
    chunk_id: str
    doc_id: str
    chunk_index: int
    total_chunks: int
    doc_title: str
    category: str
    source_url: str
    section_ref: str
    language: str
    publication_date: str
    verification_status: str
    collection_name: str

    def to_chroma_metadata(self) -> Dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "doc_id": self.doc_id,
            "chunk_index": self.chunk_index,
            "total_chunks": self.total_chunks,
            "doc_title": self.doc_title[:200],
            "category": self.category,
            "source_url": self.source_url,
            "section_ref": self.section_ref[:200],
            "language": self.language,
            "publication_date": self.publication_date,
            "verification_status": self.verification_status,
            "collection_name": self.collection_name,
        }
