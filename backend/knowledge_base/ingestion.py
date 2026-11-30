"""
Ingestion pipeline for the Cultural-RAG Knowledge Base.
Loads manifest, verifies source authenticity, parses sections, generates chunks,
and persists embeddings into ChromaDB collections.
"""
import os
import logging
from typing import Dict, List, Any, Optional
from .metadata import DocumentMetadata, CollectionName, VerificationStatus
from .manifest import ManifestBuilder
from .source_verification import SourceVerifier
from .document_parser import DocumentParser
from .chunking import ChunkingEngine, DocumentChunk
from .collection_manager import ChromaCollectionManager

logger = logging.getLogger("cultural_rag.ingestion")


class IngestionPipeline:
    """End-to-end ingestion orchestrator for verified documents."""

    def __init__(
        self,
        base_data_dir: Optional[str] = None,
        collection_manager: Optional[ChromaCollectionManager] = None,
        chunking_engine: Optional[ChunkingEngine] = None,
    ):
        if base_data_dir is None:
            self.base_data_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                "data",
                "knowledge_base",
            )
        else:
            self.base_data_dir = base_data_dir

        self.manifest_builder = ManifestBuilder(self.base_data_dir)
        self.chunker = chunking_engine or ChunkingEngine()
        self.collection_manager = collection_manager or ChromaCollectionManager()

    def run(self, force_reindex: bool = False) -> Dict[str, Any]:
        """
        Executes full ingestion workflow across all verified documents.
        """
        logger.info("Starting Cultural-RAG document ingestion...")
        documents = self.manifest_builder.build_manifest()

        if force_reindex:
            logger.info("Force reindex requested. Resetting collections...")
            self.collection_manager.reset_all()

        ingestion_results = {
            "total_documents": len(documents),
            "ingested_documents": 0,
            "skipped_documents": 0,
            "failed_documents": 0,
            "total_chunks_created": 0,
            "details": [],
        }

        for doc in documents:
            # 1. Source verification check
            is_valid, msg = SourceVerifier.verify_document(doc)
            if not is_valid:
                logger.warning(f"Skipping document {doc.doc_id}: {msg}")
                ingestion_results["skipped_documents"] += 1
                ingestion_results["details"].append({
                    "doc_id": doc.doc_id,
                    "status": "SKIPPED",
                    "reason": msg,
                })
                continue

            try:
                # 2. Parse document sections
                sections = DocumentParser.parse(doc.file_path)

                # 3. Chunk sections
                chunks = self.chunker.chunk_document(doc, sections)

                # 4. Ingest into ChromaDB collection
                target_collection = doc.collection.value
                # First delete any existing chunks for this doc to prevent duplicates
                self.collection_manager.delete_document(target_collection, doc.doc_id)
                num_added = self.collection_manager.add_chunks(target_collection, chunks)

                ingestion_results["ingested_documents"] += 1
                ingestion_results["total_chunks_created"] += num_added
                ingestion_results["details"].append({
                    "doc_id": doc.doc_id,
                    "title": doc.title,
                    "collection": target_collection,
                    "status": "INGESTED",
                    "chunks_count": num_added,
                    "sections_parsed": len(sections),
                })
                logger.info(f"Ingested {doc.doc_id} into {target_collection} ({num_added} chunks)")

            except Exception as e:
                logger.error(f"Error ingesting document {doc.doc_id}: {e}")
                ingestion_results["failed_documents"] += 1
                ingestion_results["details"].append({
                    "doc_id": doc.doc_id,
                    "status": "FAILED",
                    "error": str(e),
                })

        ingestion_results["collection_stats"] = self.collection_manager.get_stats()
        return ingestion_results
