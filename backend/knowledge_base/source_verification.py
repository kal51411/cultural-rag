"""
Source verification workflow and document authenticity checker.
Only verified official and verified peer-reviewed sources are eligible for authoritative retrieval.
"""
import hashlib
import os
from typing import Dict, Any, Tuple
from .metadata import VerificationStatus, DocumentMetadata


class SourceVerifier:
    """Verifies file hashes and authoritative eligibility."""

    @staticmethod
    def calculate_file_hash(filepath: str) -> str:
        """Computes SHA-256 hash of a document file."""
        sha256 = hashlib.sha256()
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                sha256.update(chunk)
        return sha256.hexdigest()

    @staticmethod
    def verify_document(doc_meta: DocumentMetadata) -> Tuple[bool, str]:
        """
        Validates document integrity against its stored hash and checks
        authoritative eligibility.
        """
        if not os.path.exists(doc_meta.file_path):
            return False, f"File not found at path: {doc_meta.file_path}"

        current_hash = SourceVerifier.calculate_file_hash(doc_meta.file_path)
        if current_hash != doc_meta.file_hash:
            return False, f"File integrity compromised: hash mismatch ({current_hash[:8]} vs {doc_meta.file_hash[:8]})"

        if not doc_meta.verification_status.is_authoritative:
            return False, f"Source has non-authoritative status: {doc_meta.verification_status.value}"

        return True, "Source verified authoritative"
