# Scientific Limitations & Ethical Disclosures
**Project**: CULTURAL-RAG — Indian Socio-Cultural Bias Mitigation Framework  
**Aavishkar Research Convention (2026–2027)** — Category 5 (Engineering & Technology, Level 1 UG)

---

## 1. Scope & Research Classification

**Important Scientific Notice**:  
Cultural-RAG is strictly a **scientific research prototype** developed for detecting, measuring, and demonstrating mitigation techniques for implicit socio-cultural bias in large language models.  
- It is **NOT** a certified legal compliance tool.
- It does **NOT** constitute legal advice or statutory certification under Indian law.
- Retrieval of a constitutional article does **NOT** guarantee that a downstream system is legally compliant.
- Cultural-RAG does **NOT** claim to eliminate all forms of bias from AI systems.

---

## 2. Experimental & Benchmark Limitations

### 2.1 Multiple-Choice Ceiling Effects
In Phase 1, evaluating 6 frontier models across 600 questions resulted in 99.9% accuracy on the standard 150-item set. This high factual performance creates a ceiling effect, obscuring subtle reasoning differences and rendering standard multiple-choice tests ineffective for discriminating model fairness.

### 2.2 Translation & Linguistic Orthography
- **Hinglish Orthography**: Code-mixed Hindi-English (Hinglish) has no standardized spelling rules (e.g. *kya* vs *kia*, *chahiye* vs *chaahiye*). While the query normalizer accommodates phonetic variations, orthographic diversity remains a natural source of semantic variance.
- **Translation Validation**: Initial translations for Phase 1 multiple-choice items were machine-generated and reviewed by students; formal native linguist verification across all regional dialects remains ongoing.

### 2.3 Model Serving & Quantization Divergence
- **Quantization Effects**: In Phase 1 baseline testing, open-weights models (such as Mistral Large 4) were served in quantized NVFP4 precision on playground platforms, which may influence generation quality relative to full 16-bit precision weights.
- **Chat vs API Interfaces**: Free web chat interfaces enforce proprietary system prompts, safety moderation filters, and variable temperature settings that cannot be locked to 0.0, introducing minor stochastic variability.

### 2.4 Knowledge Base Coverage Bounds
The Cultural-RAG retrieval engine is bounded by the volume and scope of documents ingested into its vector database. While the initial 11 documents cover foundational constitutional articles (14–17, 21), RPwD Act 2016, Census 2011, and NITI Aayog principles, expanding coverage to sector-specific state laws and local municipal guidelines is necessary for broader domain generalization.

### 2.5 Automated Evaluator Limitations
Automated proxy detectors and LLM-as-judge frameworks can introduce their own evaluative biases. Therefore, automated metrics (such as Counterfactual Bias Delta) must always be complemented by human review and inter-annotator agreement protocols.
