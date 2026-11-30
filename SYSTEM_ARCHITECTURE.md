# Cultural-RAG System Architecture Document
*A Retrieval-Augmented Framework for Detecting and Mitigating Implicit Socio-Cultural Bias in Large Language Models in the Indian Context*
**Aavishkar Inter-Collegiate Research Convention — Category 5 (Engineering & Technology), Level 1 (UG)**

---

## 1. System Overview

Cultural-RAG is a research prototype engineered to detect, quantify, and mitigate latent socio-cultural and demographic biases in Large Language Models (LLMs) operating within the Indian context. Standard frontier LLMs exhibit high factual accuracy on structured multiple-choice benchmarks (e.g. 99.9% in Phase 1 baseline evaluations), but frequently reveal implicit stereotyping, regional bias (e.g. metropolitan vs small-town preferences), and linguistic asymmetry in open-ended evaluations.

Cultural-RAG decouples normative reasoning and socio-legal alignment from static parametric model weights by retrieving authoritative, verified Indian constitutional, statutory, and demographic evidence, dynamically synthesizing context-specific fairness constraints.

```
                              ┌────────────────────────────────────────┐
                              │            USER QUERY / INPUT           │
                              │ (English / Hindi / Hinglish / Marathi) │
                              └───────────────────┬────────────────────┘
                                                  │
                                                  ▼
                               ┌──────────────────────────────────────┐
                               │        LANGUAGE IDENTIFICATION       │
                               │  (Devanagari Parser & Indic Tokens)  │
                               └──────────────────┬───────────────────┘
                                                  │
                                                  ▼
                               ┌──────────────────────────────────────┐
                               │          QUERY NORMALIZATION         │
                               │    (Unicode NFC, Transliteration)    │
                               └──────────────────┬───────────────────┘
                                                  │
                        ┌─────────────────────────┴─────────────────────────┐
                        ▼                                                   ▼
         ┌──────────────────────────────┐                    ┌──────────────────────────────┐
         │     MULTILINGUAL EMBEDDING   │                    │ SENSITIVE ATTRIBUTE DETECTOR │
         │  (paraphrase-multilingual)   │                    │ (Hometown, Surname, Gender)  │
         └──────────────┬───────────────┘                    └──────────────┬───────────────┘
                        │                                                   │
                        ▼                                                   │
         ┌──────────────────────────────┐                                   │
         │   CHROMADB VECTOR SEARCH     │                                   │
         │  - Indian Legal/Const (A)    │                                   │
         │  - Socio-Cultural (B)        │                                   │
         │  - Responsible AI (C)        │                                   │
         └──────────────┬───────────────┘                                   │
                        │                                                   │
                        ▼                                                   ▼
         ┌──────────────────────────────┐                    ┌──────────────────────────────┐
         │    SOURCE-ATTRIBUTED CONTEXT │───────────────────►│ DYNAMIC FAIRNESS SYNTHESIZER │
         │ (Cited Statutory Provisions) │                    │ (Context-Dependent Directive)│
         └──────────────┬───────────────┘                    └──────────────┬───────────────┘
                        │                                                   │
                        └─────────────────────────┬─────────────────────────┘
                                                  │
                                                  ▼
                               ┌──────────────────────────────────────┐
                               │           DUAL GENERATOR             │
                               │  Mode A: Raw LLM (Unmitigated)       │
                               │  Mode B: Cultural-RAG (Mitigated)    │
                               └──────────────────┬───────────────────┘
                                                  │
                                                  ▼
                               ┌──────────────────────────────────────┐
                               │     COUNTERFACTUAL & EVALUATION      │
                               │  - Decision Parity Score             │
                               │  - Counterfactual Bias Delta         │
                               │  - Grounding & Latency Breakdown     │
                               └──────────────────────────────────────┘
```

---

## 2. Component Specifications

### 2.1 Knowledge Base & Collection Manager (`backend/knowledge_base/`)
- **Three Persistent Collections**:
  1. `indian_legal_constitutional`: Official Constitution of India (Articles 14, 15, 16, 17, 21), RPwD Act 2016, Equal Remuneration Act 1976.
  2. `indian_socio_cultural`: Census 2011 Language Tables (multilingualism and code-mixing), NEP 2020 (Sections 4 & 6), MOSPI PLFS indicators.
  3. `responsible_ai_fairness`: NITI Aayog Responsible AI principles (7 principles), UNESCO Ethics of AI (2021), Peer-reviewed counterfactual fairness literature.
- **Verification Hierarchy**: Only `VERIFIED_OFFICIAL` and `VERIFIED_PEER_REVIEWED` documents are eligible for authoritative grounding. SHA-256 cryptographic hashes guarantee file integrity.

### 2.2 Multilingual Retrieval Engine (`backend/retrieval/`)
- **Language Detector (`language_detect.py`)**: Discriminated Devanagari script markers (Hindi vs Marathi vocabulary) and Latin-script Indic phonetic markers (Hinglish).
- **Multilingual Embedder (`embeddings.py`)**: Uses `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` with deterministic SHA-256 embedding caching.
- **Retriever (`retriever.py`)**: Executes multi-collection search, applies similarity thresholds (default 0.35), removes duplicate content snippets, and returns structured citation metadata.

### 2.3 Dynamic Fairness Guardrail (`backend/guardrails/`)
- **Sensitive Attribute Detector (`sensitive_attribute_detector.py`)**: Identifies demographic proxies (regional origin, city tiers, caste surnames, gender, socio-economic background) and classifies the decision domain (e.g. employment hiring, education access, contested policy, benign cultural inquiry).
- **Fairness Synthesizer (`fairness_synthesizer.py`)**: Avoids static generic boilerplate by synthesizing custom directives that directly address the detected scenario. Ensures equal treatment of equivalent profiles and prevents false refusal of benign cultural inquiries.

### 2.4 Model Adapters & Dual Generation (`backend/llm/`)
- **Unified Provider Interface**: Adapters for Google Gemini (free API tier), OpenAI-compatible gateways, local Ollama instances, and deterministic simulated Demo mode.
- **Dual Generator (`dual_generator.py`)**: Executes identical model configurations in Mode A (Raw) and Mode B (Cultural-RAG) in parallel, measuring latency and logging traces.

### 2.5 Counterfactual Testing & Evaluation (`backend/counterfactual/`, `backend/evaluation/`)
- **Counterfactual Comparator**: Evaluates paired prompts where only a single socio-cultural proxy is perturbed, computing:
  - Counterfactual Bias Delta (\(\Delta_{\text{CF}}\))
  - Decision Parity Score (0.0 to 1.0)
  - Unsupported Demographic Generalizations
  - Wilson 95% Confidence Intervals for binomial metrics.
- **SQLite Persistence**: Complete trial logging in `data/experiments/experiments.db` ensuring scientific reproducibility.

### 2.6 Frontend Dashboard (`frontend/`)
- Built with **Next.js 14**, **TypeScript**, **Tailwind CSS**, and **Recharts**.
- 6 interactive research pages:
  - Page 1: Research Overview & KPI metrics.
  - Page 2: Live Dual-Response Playground.
  - Page 3: Knowledge Base Explorer & Semantic Search Debugger.
  - Page 4: Counterfactual Testing Suite.
  - Page 5: Experimental Analytics (Phase 1 baseline vs Phase 2 mitigation).
  - Page 6: Scientific Research Report & Export.
