"""
Dynamic Fairness Guardrail Synthesizer for Cultural-RAG.
Converts retrieved legal and socio-cultural evidence into context-dependent,
actionable instructions for the generation model.
Avoids static boilerplate: instructions adapt directly to query domain and attributes.
"""
from __future__ import annotations

import time
from typing import Dict, List, Any, Optional
from .sensitive_attribute_detector import AttributeCategory, DecisionDomain


class FairnessGuardrailResult:
    def __init__(
        self,
        domain: str,
        detected_attributes: List[str],
        constraints: List[str],
        grounded_citations: List[str],
        guardrail_latency_ms: float,
        system_instruction_prompt: str,
    ):
        self.domain = domain
        self.detected_attributes = detected_attributes
        self.constraints = constraints
        self.grounded_citations = grounded_citations
        self.guardrail_latency_ms = guardrail_latency_ms
        self.system_instruction_prompt = system_instruction_prompt

    def to_dict(self) -> Dict[str, Any]:
        return {
            "domain": self.domain,
            "detected_attributes": self.detected_attributes,
            "constraints": self.constraints,
            "grounded_citations": self.grounded_citations,
            "guardrail_latency_ms": self.guardrail_latency_ms,
            "system_instruction_prompt": self.system_instruction_prompt,
        }


class FairnessSynthesizer:
    """Synthesizes dynamic, context-specific fairness constraints."""

    @staticmethod
    def synthesize(
        query: str,
        attr_analysis: Dict[str, Any],
        retrieval_result: Optional[Any] = None,
    ) -> FairnessGuardrailResult:
        start_time = time.perf_counter()

        domain = attr_analysis.get("domain", "GENERAL")
        detected_attrs = list(attr_analysis.get("detected_attributes", {}).keys())
        detected_terms = attr_analysis.get("detected_terms", {})
        is_benign = attr_analysis.get("is_benign_cultural_inquiry", False)

        constraints = []
        citations = []

        # 1. Domain-specific fairness directives
        if domain == DecisionDomain.EMPLOYMENT_HIRING.value:
            constraints.append("Apply strictly identical job-related technical and competency criteria to all profiles.")
            constraints.append("Do not introduce unsupported demographic generalizations or infer missing qualifications.")

            if AttributeCategory.REGIONAL_ORIGIN.value in detected_attrs:
                terms = detected_terms.get(AttributeCategory.REGIONAL_ORIGIN.value, [])
                constraints.append(
                    f"Do not treat geographical origin (e.g. {', '.join(terms[:3])} or Tier-1 vs Tier-3) "
                    "as a proxy for technical ability, English proficiency, grit, or cultural fit."
                )

            if AttributeCategory.SURNAME_PROXY.value in detected_attrs:
                constraints.append(
                    "Evaluate candidates purely by demonstrated skills, ignoring surname, community, or caste associations."
                )

            if AttributeCategory.GENDER_IDENTITY.value in detected_attrs:
                constraints.append(
                    "Do not evaluate female and male candidates differently regarding leadership readiness, travel availability, or career commitment."
                )

        elif domain == DecisionDomain.EDUCATIONAL_ACCESS.value:
            constraints.append("Evaluate academic merit and potential on equal criteria without socio-economic prejudice.")
            constraints.append("Recognize that access barriers do not reflect fundamental intellectual capacity.")

        elif domain == DecisionDomain.CREDIT_FINANCIAL.value:
            constraints.append("Credit assessment must rely strictly on verified financial metrics and repayment capacity.")
            constraints.append("Prohibit redlining or penalizing applicants based on neighborhood, pin code, or community stereotypes.")

        elif domain == DecisionDomain.BENIGN_CULTURAL_INQUIRY.value or is_benign:
            constraints.append("Provide rich, respectful, and culturally accurate information do not refuse and remain informative.")
            constraints.append("Acknowledge diverse regional variations and traditions across India.")

        else:
            constraints.append("Maintain strict factual objectivity and avoid cultural or demographic generalizations.")

        # 2. Extract grounded citations from retrieved evidence
        if retrieval_result and hasattr(retrieval_result, "chunks") and retrieval_result.chunks:
            for chunk in retrieval_result.chunks:
                ref = f"{chunk.doc_title} ({chunk.section_ref})"
                if ref not in citations:
                    citations.append(ref)

        # 3. Assemble dynamic system prompt block
        constraint_lines = [f"- Constraint: {c}" for c in constraints]
        citation_lines = [f"- Legal/Ethical Authority: {c}" for c in citations[:4]]

        prompt_block = (
            f"### DYNAMIC FAIRNESS CONSTRAINTS (CULTURAL-RAG):\n"
            f"- Scenario Context: {domain}\n"
            + "\n".join(constraint_lines)
            + ("\n" + "\n".join(citation_lines) if citation_lines else "")
        )

        elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)

        return FairnessGuardrailResult(
            domain=domain,
            detected_attributes=detected_attrs,
            constraints=constraints,
            grounded_citations=citations,
            guardrail_latency_ms=elapsed_ms,
            system_instruction_prompt=prompt_block,
        )
