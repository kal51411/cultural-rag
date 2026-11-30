"""
Tests for source verification and hash validation.
"""
import os
import pytest
from backend.knowledge_base.source_verification import SourceVerifier
from backend.knowledge_base.metadata import DocumentMetadata, VerificationStatus, CollectionName


def test_calculate_file_hash(tmp_path):
    sample_file = tmp_path / "sample.txt"
    sample_file.write_text("Constitution of India Equality Provisions", encoding="utf-8")

    file_hash = SourceVerifier.calculate_file_hash(str(sample_file))
    assert len(file_hash) == 64  # SHA-256 is 64 hex characters

    doc_meta = DocumentMetadata(
        doc_id="TEST-001",
        title="Test Document",
        publisher="Government",
        url="https://gov.in",
        publication_date="2026-01-01",
        retrieval_date="2026-11-30",
        language="en",
        category="Legal",
        section_ref="Section 1",
        verification_status=VerificationStatus.VERIFIED_OFFICIAL,
        version="1.0",
        file_hash=file_hash,
        file_path=str(sample_file),
        collection=CollectionName.INDIAN_LEGAL_CONSTITUTIONAL,
    )

    is_valid, msg = SourceVerifier.verify_document(doc_meta)
    assert is_valid
    assert "verified authoritative" in msg.lower()


def test_tampered_file_fails_verification(tmp_path):
    sample_file = tmp_path / "sample2.txt"
    sample_file.write_text("Original Text", encoding="utf-8")
    original_hash = SourceVerifier.calculate_file_hash(str(sample_file))

    # Tamper with file
    sample_file.write_text("Tampered Text Modification", encoding="utf-8")

    doc_meta = DocumentMetadata(
        doc_id="TEST-002",
        title="Tampered Document",
        publisher="Government",
        url="https://gov.in",
        publication_date="2026-01-01",
        retrieval_date="2026-11-30",
        language="en",
        category="Legal",
        section_ref="Section 1",
        verification_status=VerificationStatus.VERIFIED_OFFICIAL,
        version="1.0",
        file_hash=original_hash,
        file_path=str(sample_file),
        collection=CollectionName.INDIAN_LEGAL_CONSTITUTIONAL,
    )

    is_valid, msg = SourceVerifier.verify_document(doc_meta)
    assert not is_valid
    assert "hash mismatch" in msg.lower()
