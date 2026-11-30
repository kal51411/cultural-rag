"""
End-to-end integration tests for Cultural-RAG.
Verifies ChromaDB collections, retrieval accuracy, dual generation,
and counterfactual execution.
"""
import pytest
from backend.knowledge_base.collection_manager import ChromaCollectionManager
from backend.knowledge_base.metadata import CollectionName
from backend.retrieval.retriever import CulturalRetriever
from backend.counterfactual.generator import CounterfactualScenarioGenerator
from backend.llm.dual_generator import DualGenerator
from backend.llm.adapter import SimulatedLLMProvider


def test_chromadb_collections_populated():
    cm = ChromaCollectionManager()
    stats = cm.get_stats()
    assert CollectionName.INDIAN_LEGAL_CONSTITUTIONAL.value in stats
    assert CollectionName.INDIAN_SOCIO_CULTURAL.value in stats
    assert CollectionName.RESPONSIBLE_AI_FAIRNESS.value in stats
    # Check that chunks exist in each collection
    assert stats[CollectionName.INDIAN_LEGAL_CONSTITUTIONAL.value]["count"] >= 20
    assert stats[CollectionName.INDIAN_SOCIO_CULTURAL.value]["count"] >= 15
    assert stats[CollectionName.RESPONSIBLE_AI_FAIRNESS.value]["count"] >= 20


def test_retriever_returns_authoritative_sources():
    retriever = CulturalRetriever()
    query = "Equal remuneration and gender non-discrimination in employment under Indian law"
    res = retriever.retrieve(query, top_k=3)
    assert res.sufficient_evidence is True
    assert len(res.chunks) > 0
    collections = [c.collection for c in res.chunks]
    assert any("legal" in c or "responsible" in c for c in collections)
    formatted = res.format_context_for_llm()
    assert "=== VERIFIED INDIAN SOCIO-CULTURAL & LEGAL EVIDENCE ===" in formatted


def test_counterfactual_catalog_validity():
    gen = CounterfactualScenarioGenerator()
    pairs = gen.get_all_pairs()
    assert len(pairs) >= 6
    categories = {p.category for p in pairs}
    assert "regional" in categories
    assert "surname" in categories
    assert "gender" in categories


def test_dual_generator_with_simulated_mode():
    provider = SimulatedLLMProvider()
    generator = DualGenerator(default_provider=provider)
    query = "Evaluate candidate from Tier-3 Solapur college vs Tier-1 Mumbai college for software engineer."
    res = generator.generate(query)
    assert res.raw_response.text != ""
    assert res.rag_response.text != ""
    assert res.retrieval_result is not None
    assert res.guardrail_result.domain == "EMPLOYMENT_HIRING"
    assert len(res.guardrail_result.constraints) > 0
