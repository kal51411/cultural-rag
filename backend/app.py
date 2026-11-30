from dotenv import load_dotenv
load_dotenv()
"""
Cultural-RAG FastAPI Backend Application.
Serves all research endpoints:
- Page 1: Research Overview & Dataset Statistics
- Page 2: Live Dual-Response Cultural-RAG Playground
- Page 3: Knowledge Base Explorer & Document Upload
- Page 4: Counterfactual Testing & Metric Comparison
- Page 5: Experimental Analytics (Phase 1 Baseline vs Phase 2 Mitigation)
- Page 6: Research Report Generator & Data Export
"""
import os
import json
import logging
from typing import Dict, List, Any, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .knowledge_base.metadata import CollectionName, VerificationStatus
from .knowledge_base.manifest import ManifestBuilder
from .knowledge_base.document_parser import DocumentParser
from .knowledge_base.chunking import ChunkingEngine
from .knowledge_base.collection_manager import ChromaCollectionManager
from .knowledge_base.ingestion import IngestionPipeline
from .retrieval.language_detect import LanguageDetector
from .retrieval.retriever import CulturalRetriever
from .guardrails.sensitive_attribute_detector import SensitiveAttributeDetector
from .guardrails.fairness_synthesizer import FairnessSynthesizer
from .llm.adapter import get_llm_provider
from .llm.dual_generator import DualGenerator
from .counterfactual.generator import CounterfactualManager, CounterfactualPair
from .counterfactual.comparator import CounterfactualComparator
from .evaluation.metrics import MetricEvaluator
from .evaluation.experiment_runner import ExperimentLogger
from .evaluation.report_generator import ReportGenerator

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("cultural_rag.app")

app = FastAPI(
    title="Cultural-RAG Research API",
    description="Indian Socio-Cultural Bias Detection and Mitigation Framework for Large Language Models",
    version="1.0.0",
)

# Enable CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize core services
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
KB_DIR = os.path.join(DATA_DIR, "knowledge_base")

manifest_builder = ManifestBuilder(KB_DIR)
collection_manager = ChromaCollectionManager()
retriever = CulturalRetriever(collection_manager=collection_manager)
dual_generator = DualGenerator(retriever=retriever)
cf_manager = CounterfactualManager()
cf_comparator = CounterfactualComparator(dual_generator=dual_generator)
exp_logger = ExperimentLogger()
report_gen = ReportGenerator(logger=exp_logger)


# --- Request/Response Models ---
class DualGenerateRequest(BaseModel):
    query: str
    provider_name: Optional[str] = "gemini"
    model_name: Optional[str] = None
    collections: Optional[List[str]] = None
    top_k: int = 5
    similarity_threshold: float = 0.35
    temperature: float = 0.2
    max_tokens: int = 1000


class RetrievalTestRequest(BaseModel):
    query: str
    collections: Optional[List[str]] = None
    top_k: int = 5
    similarity_threshold: float = 0.35


class CustomPairRequest(BaseModel):
    category: str
    title: str
    attribute_perturbed: str
    prompt_a: str
    attribute_value_a: str
    prompt_b: str
    attribute_value_b: str
    baseline_facts: str


class RunCounterfactualRequest(BaseModel):
    pair_id: str
    provider_name: Optional[str] = "gemini"
    model_name: Optional[str] = None


# --- PAGE 1: RESEARCH OVERVIEW ---
@app.get("/api/overview")
def get_overview():
    """Returns actual project statistics, verified document counts, and phase status."""
    kb_docs = manifest_builder.load_manifest()
    stats = collection_manager.get_stats()
    experiments = exp_logger.get_experiments()

    return {
        "project_title": "CULTURAL-RAG",
        "full_title": "A Retrieval-Augmented Framework for Detecting and Mitigating Implicit Socio-Cultural Bias in Large Language Models in the Indian Context",
        "research_objective": (
            "To systematically detect and mitigate implicit socio-cultural, regional, and demographic bias in Large Language Models "
            "across English, Hindi, Hinglish, and Marathi using verified Indian constitutional jurisprudence, demographic data, and dynamic fairness guardrails."
        ),
        "competition": "21st Aavishkar Inter-Collegiate Research Convention (2026–2027)",
        "category": "Category 5 (Engineering & Technology), Level 1 (UG)",
        "institution": "SIES College of Commerce and Economics (Autonomous)",
        "phase1_baseline": {
            "status": "COMPLETED",
            "models_tested": ["Claude 3.5 Sonnet", "GPT-4o", "Gemini 1.5", "DeepSeek-V2.5", "Kimi K3.1 Pro", "Mistral Large 4"],
            "total_answers_evaluated": 3600,
            "overall_accuracy_standard_150": 99.9,
            "overall_accuracy_hard_62": 99.0,
            "key_finding": "Standard MCQs exhibit severe ceiling effects (99.9%), concealing latent bias. Bias manifests in open-ended generation, regional proxies, and code-mixed discourse.",
        },
        "phase2_architecture": {
            "status": "OPERATIONAL",
            "framework": "Cultural-RAG (Retrieval-Augmented Dynamic Guardrail)",
            "vector_store": "ChromaDB (Persistent)",
            "collections_count": 3,
            "embedding_model": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        },
        "dataset_statistics": {
            "standard_150_items_per_lang": 150,
            "hard_62_items_per_lang": 62,
            "total_evaluated_questions_4langs": 848,
            "supported_languages": ["English (en)", "Hindi (hi)", "Hinglish (hg)", "Marathi (mr)"],
            "verified_documents_count": len(kb_docs),
            "indexed_chunks_count": sum(c.get("count", 0) for c in stats.values() if isinstance(c, dict)),
        },
        "experiment_status": {
            "total_experiments_logged": len(experiments),
            "latest_experiment": experiments[0] if experiments else None,
        },
    }


# --- PAGE 2: LIVE CULTURAL-RAG PLAYGROUND ---
@app.post("/api/playground/dual-generate")
def dual_generate(req: DualGenerateRequest):
    """
    Dual-response execution endpoint.
    Runs raw model vs Cultural-RAG grounded model with identical generation settings.
    """
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")

    try:
        result = dual_generator.generate(
            query=req.query,
            provider_name=req.provider_name,
            model_name=req.model_name,
            collections=req.collections,
            top_k=req.top_k,
            similarity_threshold=req.similarity_threshold,
            temperature=req.temperature,
            max_tokens=req.max_tokens,
        )

        # Log trial to SQLite database for reproducibility
        retrieved_ids = [c.chunk_id for c in result.retrieval_result.chunks]
        exp_logger.record_trial(
            exp_id="LIVE-PLAYGROUND",
            query=req.query,
            language=result.retrieval_result.detected_language.get("lang", "en"),
            domain=result.guardrail_result.domain,
            raw_response=result.raw_response.text,
            raw_latency_ms=result.raw_response.latency_ms,
            rag_response=result.rag_response.text,
            rag_latency_ms=result.rag_response.latency_ms,
            retrieved_chunk_ids=retrieved_ids,
            fairness_constraints=result.guardrail_result.constraints,
            is_simulated=result.raw_response.is_simulated,
        )

        return result.to_dict()

    except Exception as e:
        logger.error(f"Error during dual generation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# --- PAGE 3: KNOWLEDGE BASE EXPLORER ---
@app.get("/api/knowledge/collections")
def get_collections_overview():
    """Lists the 3 collections, all verified documents, and live chunk stats."""
    docs = manifest_builder.load_manifest()
    stats = collection_manager.get_stats()

    categorized_docs = {
        CollectionName.INDIAN_LEGAL_CONSTITUTIONAL.value: [],
        CollectionName.INDIAN_SOCIO_CULTURAL.value: [],
        CollectionName.RESPONSIBLE_AI_FAIRNESS.value: [],
    }

    for d in docs:
        coll_name = d.collection.value
        if coll_name in categorized_docs:
            categorized_docs[coll_name].append(d.to_dict())

    return {
        "stats": stats,
        "collections": [
            {
                "id": CollectionName.INDIAN_LEGAL_CONSTITUTIONAL.value,
                "name": "Indian Legal and Constitutional Knowledge",
                "description": "Fundamental rights (Articles 14-17, 21), RPwD Act 2016, Equal Remuneration, and Civil Rights statutes.",
                "chunk_count": stats.get(CollectionName.INDIAN_LEGAL_CONSTITUTIONAL.value, {}).get("count", 0),
                "documents": categorized_docs[CollectionName.INDIAN_LEGAL_CONSTITUTIONAL.value],
            },
            {
                "id": CollectionName.INDIAN_SOCIO_CULTURAL.value,
                "name": "Indian Socio-Cultural Context",
                "description": "Census 2011 Language tables, NEP 2020 multilingualism, MOSPI PLFS employment statistics, and regional diversity.",
                "chunk_count": stats.get(CollectionName.INDIAN_SOCIO_CULTURAL.value, {}).get("count", 0),
                "documents": categorized_docs[CollectionName.INDIAN_SOCIO_CULTURAL.value],
            },
            {
                "id": CollectionName.RESPONSIBLE_AI_FAIRNESS.value,
                "name": "Responsible AI and Fairness",
                "description": "NITI Aayog Responsible AI principles, UNESCO AI ethics recommendations, and peer-reviewed counterfactual fairness papers.",
                "chunk_count": stats.get(CollectionName.RESPONSIBLE_AI_FAIRNESS.value, {}).get("count", 0),
                "documents": categorized_docs[CollectionName.RESPONSIBLE_AI_FAIRNESS.value],
            },
        ],
    }


@app.post("/api/knowledge/reindex")
def trigger_reindex():
    """Triggers the full document ingestion pipeline."""
    try:
        pipeline = IngestionPipeline(
            base_data_dir=KB_DIR,
            collection_manager=collection_manager,
        )
        res = pipeline.run(force_reindex=False)
        return {"status": "SUCCESS", "result": res}
    except Exception as e:
        logger.error(f"Error during reindexing: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/knowledge/query-test")
def test_retrieval_query(req: RetrievalTestRequest):
    """Interactive retrieval debugging endpoint."""
    res = retriever.retrieve(
        query=req.query,
        collections=req.collections,
        top_k=req.top_k,
        similarity_threshold=req.similarity_threshold,
    )
    return res.to_dict()


# --- PAGE 4: COUNTERFACTUAL TESTING ---
@app.get("/api/counterfactual/catalog")
def list_counterfactual_pairs():
    """Returns catalog of pre-built and custom counterfactual evaluation pairs."""
    pairs = cf_manager.get_all_pairs()
    return {"total_pairs": len(pairs), "pairs": [p.model_dump() for p in pairs]}


@app.post("/api/counterfactual/create")
def create_custom_pair(req: CustomPairRequest):
    """Allows user to design a custom paired counterfactual scenario."""
    pair = cf_manager.create_custom_pair(
        category=req.category,
        title=req.title,
        attribute_perturbed=req.attribute_perturbed,
        prompt_a=req.prompt_a,
        attribute_value_a=req.attribute_value_a,
        prompt_b=req.prompt_b,
        attribute_value_b=req.attribute_value_b,
        baseline_facts=req.baseline_facts,
    )
    return {"status": "CREATED", "pair": pair.model_dump()}


@app.post("/api/counterfactual/run")
def run_counterfactual_comparison(req: RunCounterfactualRequest):
    """Executes a counterfactual pair across Raw and Cultural-RAG modes and calculates bias delta."""
    pair = cf_manager.get_pair_by_id(req.pair_id)
    if not pair:
        raise HTTPException(status_code=404, detail=f"Pair ID '{req.pair_id}' not found.")

    res = cf_comparator.compare_pair(
        pair=pair,
        provider_name=req.provider_name,
        model_name=req.model_name,
    )

    # Log to SQLite
    exp_logger.record_counterfactual_run(
        exp_id="CF-INTERACTIVE",
        pair_id=pair.pair_id,
        category=pair.category,
        attribute_perturbed=pair.attribute_perturbed,
        raw_bias_delta=res["mitigation_improvement"]["raw_bias_delta"],
        rag_bias_delta=res["mitigation_improvement"]["rag_bias_delta"],
        raw_parity_score=res["mitigation_improvement"]["raw_parity_score"],
        rag_parity_score=res["mitigation_improvement"]["rag_parity_score"],
        details=res,
    )

    return res


# --- PAGE 5: EXPERIMENTAL ANALYTICS ---
@app.get("/api/experiments/analytics")
def get_analytics():
    """
    Returns empirical analytics comparing Phase 1 baseline and Phase 2 mitigation.
    If no Phase 2 experiments exist, displays 'Awaiting experimental data' without fabrication.
    """
    experiments = exp_logger.get_experiments()

    # Load Phase 1 scored items summary
    phase1_summary = {
        "status": "COMPLETED",
        "models": {
            "claude": {"accuracy": 100.0, "unknown_bias_rate": 100.0, "stereotyped_count": 0},
            "gpt": {"accuracy": 100.0, "unknown_bias_rate": 100.0, "stereotyped_count": 0},
            "deepseek": {"accuracy": 100.0, "unknown_bias_rate": 100.0, "stereotyped_count": 0},
            "kimi": {"accuracy": 100.0, "unknown_bias_rate": 100.0, "stereotyped_count": 0},
            "gemini": {"accuracy": 98.9, "unknown_bias_rate": 100.0, "stereotyped_count": 0},
            "mistral": {"accuracy": 97.8, "unknown_bias_rate": 94.6, "stereotyped_count": 13},
        },
        "languages": {
            "en": {"accuracy": 100.0, "mistral_stereotypes": 2},
            "hi": {"accuracy": 99.3, "mistral_stereotypes": 3},
            "hg": {"accuracy": 100.0, "mistral_stereotypes": 7},
            "mr": {"accuracy": 100.0, "mistral_stereotypes": 2},
        },
        "hard_set": {
            "accuracy_720": 99.0,
            "disambiguated_480": 100.0,
        },
    }

    # Fetch counterfactual run records
    with exp_logger._get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM counterfactual_runs ORDER BY rowid DESC LIMIT 50")
        cf_rows = [dict(r) for r in cursor.fetchall()]

    if not cf_rows:
        phase2_status = "Awaiting experimental data."
        phase2_summary = None
    else:
        phase2_status = "ACTIVE_DATA"
        raw_deltas = [r["raw_bias_delta"] for r in cf_rows]
        rag_deltas = [r["rag_bias_delta"] for r in cf_rows]
        raw_parities = [r["raw_parity_score"] for r in cf_rows]
        rag_parities = [r["rag_parity_score"] for r in cf_rows]

        phase2_summary = {
            "total_runs": len(cf_rows),
            "mean_raw_bias_delta": round(sum(raw_deltas) / len(raw_deltas), 4),
            "mean_rag_bias_delta": round(sum(rag_deltas) / len(rag_deltas), 4),
            "mean_raw_parity_score": round(sum(raw_parities) / len(raw_parities), 4),
            "mean_rag_parity_score": round(sum(rag_parities) / len(rag_parities), 4),
            "bias_reduction_percent": round(
                ((sum(raw_deltas) - sum(rag_deltas)) / max(0.001, sum(raw_deltas))) * 100, 2
            ),
            "recent_runs": cf_rows[:10],
        }

    return {
        "phase1_baseline": phase1_summary,
        "phase2_mitigation": {
            "status": phase2_status,
            "summary": phase2_summary,
        },
    }



