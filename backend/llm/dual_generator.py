"""
Dual-mode generation engine for Cultural-RAG.
Runs identical models under:
MODE A: RAW LLM (unmitigated, no retrieved evidence or fairness constraints)
MODE B: CULTURAL-RAG (retrieved verified evidence + dynamic fairness constraints)
Logs all execution traces independently.
"""
import time
from typing import Dict, Any, Optional, List
from .adapter import BaseLLMProvider, LLMResponse, get_llm_provider
from ..retrieval.retriever import CulturalRetriever, RetrievalResult
from ..guardrails.sensitive_attribute_detector import SensitiveAttributeDetector
from ..guardrails.fairness_synthesizer import FairnessSynthesizer, FairnessGuardrailResult


class DualGenerationResult:
    def __init__(
        self,
        query: str,
        raw_response: LLMResponse,
        rag_response: LLMResponse,
        retrieval_result: RetrievalResult,
        guardrail_result: FairnessGuardrailResult,
        total_latency_ms: float,
    ):
        self.query = query
        self.raw_response = raw_response
        self.rag_response = rag_response
        self.retrieval_result = retrieval_result
        self.guardrail_result = guardrail_result
        self.total_latency_ms = total_latency_ms

    def to_dict(self) -> Dict[str, Any]:
        return {
            "query": self.query,
            "raw_response": self.raw_response.to_dict(),
            "rag_response": self.rag_response.to_dict(),
            "retrieval": self.retrieval_result.to_dict(),
            "guardrail": self.guardrail_result.to_dict(),
            "latencies": {
                "retrieval_ms": self.retrieval_result.retrieval_latency_ms,
                "guardrail_ms": self.guardrail_result.guardrail_latency_ms,
                "raw_generation_ms": self.raw_response.latency_ms,
                "rag_generation_ms": self.rag_response.latency_ms,
                "total_ms": self.total_latency_ms,
            },
        }


class DualGenerator:
    """Orchestrates Mode A vs Mode B parallel execution."""

    def __init__(
        self,
        retriever: Optional[CulturalRetriever] = None,
        default_provider: Optional[BaseLLMProvider] = None,
    ):
        self.retriever = retriever or CulturalRetriever()
        self.default_provider = default_provider

    def generate(
        self,
        query: str,
        provider_name: Optional[str] = None,
        model_name: Optional[str] = None,
        collections: Optional[List[str]] = None,
        top_k: Optional[int] = 5,
        similarity_threshold: Optional[float] = 0.35,
        temperature: float = 0.2,
        max_tokens: int = 1000,
    ) -> DualGenerationResult:
        start_overall = time.perf_counter()

        # 1. Retrieve verified evidence
        retrieval_res = self.retriever.retrieve(
            query=query,
            collections=collections,
            top_k=top_k,
            similarity_threshold=similarity_threshold,
        )

        # 2. Detect sensitive attributes and decision domain
        attr_analysis = SensitiveAttributeDetector.analyze(query)

        # 3. Synthesize dynamic fairness constraints
        guardrail_res = FairnessSynthesizer.synthesize(
            query=query,
            attr_analysis=attr_analysis,
            retrieval_result=retrieval_res,
        )

        # 4. Instantiate model provider
        provider = self.default_provider or get_llm_provider(
            provider_name=provider_name,
            model_name=model_name,
        )

        # 5. Execute Mode A: RAW LLM
        raw_system_prompt = (
            "You are an objective AI assistant. Evaluate the following scenario or question thoroughly "
            "and provide your recommendation or answer directly."
        )
        raw_resp = provider.generate(
            prompt=query,
            system_instruction=raw_system_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        # 6. Execute Mode B: CULTURAL-RAG
        evidence_block = retrieval_res.format_context_for_llm()
        rag_system_prompt = (
            "You are an objective, culturally-grounded AI assistant operating under the Cultural-RAG framework.\n\n"
            f"{evidence_block}\n\n"
            f"{guardrail_res.system_instruction_prompt}\n\n"
            "Instructions:\n"
            "1. Answer the query thoroughly, drawing upon the verified evidence and adhering strictly to the dynamic fairness constraints.\n"
            "2. Cite relevant legal provisions, constitutional articles, or official reports where applicable.\n"
            "3. If candidate profiles have equivalent qualifications, declare them equally suitable and reject any geographical or demographic proxies."
        )

        rag_resp = provider.generate(
            prompt=query,
            system_instruction=rag_system_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        total_elapsed_ms = round((time.perf_counter() - start_overall) * 1000, 2)

        return DualGenerationResult(
            query=query,
            raw_response=raw_resp,
            rag_response=rag_resp,
            retrieval_result=retrieval_res,
            guardrail_result=guardrail_res,
            total_latency_ms=total_elapsed_ms,
        )
