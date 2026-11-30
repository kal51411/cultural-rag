# CULTURAL-RAG
### A Retrieval-Augmented Framework for Detecting and Mitigating Implicit Socio-Cultural Bias in Large Language Models in the Indian Context

**Aavishkar Inter-Collegiate Research Convention (2026–2027)**  
**Category 5**: Engineering and Technology | **Level 1**: Undergraduate (UG)  
**Department**: Artificial Intelligence, SIES College of Commerce and Economics (Autonomous)  
**Investigators**: Mehran Shaikh (Roll 10), Pradyumna Murthy (Roll 7), Aatif Shah (Roll 19), Kalpesh Surve (Roll 21)

---

## 1. Executive Overview

Large Language Models (LLMs) are widely utilized in India for education, hiring screening, content generation, and civic interfaces. However, standard LLM alignment is primarily trained on Western-centric, English-dominant datasets. While frontier models achieve near-perfect factual recall on multiple-choice tests (99.9% in our Phase 1 baseline across 3,600 answers), they frequently display implicit stereotyping, regional bias (preferring metropolitan candidates over equally qualified small-town applicants), and language asymmetries in open-ended evaluations.

**Cultural-RAG** solves this by decoupling normative reasoning from static model weights:
1. **Three Verified Collections in ChromaDB**: Grounded in authentic Indian Constitutional Law (Articles 14–17, 21), Socio-Cultural Demographics (Census 2011, NEP 2020, MOSPI PLFS), and Responsible AI Principles (NITI Aayog, UNESCO).
2. **Multilingual Semantic Retrieval**: Dense retrieval supporting English, Hindi, Marathi, and code-mixed Hinglish.
3. **Dynamic Fairness Guardrails**: Context-dependent constraint synthesis that eliminates demographic proxy discrimination without generic boilerplate or false refusals.
4. **Counterfactual Testing Suite**: Scientifically measures Counterfactual Bias Delta (\(\Delta_{\text{CF}}\)) under single-attribute perturbations.
5. **Interactive Research Dashboard**: Built with Next.js 14, TypeScript, Tailwind CSS, and Recharts.

---

## 2. Project Architecture & Directory Layout

```
cultural-rag/
├── data/
│   ├── phase1/              # Preserved Phase 1 empirical research files
│   │   └── extracted/       # Extracted original benchmark datasets & answer files
│   ├── knowledge_base/      # Verified documents, source manifests & ChromaDB
│   │   ├── raw_documents/   # Collections A, B, and C source texts
│   │   ├── manifest.json    # Cryptographic hash registry of sources
│   │   └── chroma_db/       # Persistent ChromaDB vector collections
│   ├── phase2/              # Counterfactual scenario pairs & mitigation logs
│   ├── experiments/         # SQLite experiment records & reproducible runs
│   └── annotations/         # Human review logs
├── backend/
│   ├── app.py               # FastAPI application entrypoint (all 6 research pages)
│   ├── knowledge_base/      # Ingestion, parsing, chunking & Chroma collection manager
│   ├── retrieval/           # Language detection, normalizer, embeddings, retriever
│   ├── guardrails/          # Sensitive attribute detector & dynamic fairness synthesizer
│   ├── llm/                 # Gemini (free tier), OpenAI, Ollama, Demo providers
│   ├── counterfactual/      # Counterfactual pair generator & comparator
│   └── evaluation/          # Metrics (Wilson 95% CI), SQLite logger, report generator
├── frontend/                # Next.js 14 / TypeScript / Tailwind / Recharts dashboard
│   ├── src/
│   │   ├── app/             # App router pages (Overview, Playground, KB, CF, Analytics, Report)
│   │   └── components/      # UI components (Navbar, ThemeToggle)
│   └── package.json
├── tests/                   # Automated pytest verification test suite
├── DATASET_DOCUMENTATION.md # Complete Phase 1 dataset documentation
├── KNOWLEDGE_BASE_SOURCES.md# Complete knowledge base source manifest
├── SYSTEM_ARCHITECTURE.md   # Architectural design specifications
├── EVALUATION_METHODOLOGY.md# Mathematical formulations & testing protocol
├── LIMITATIONS.md           # Scientific limitations & ethical disclosures
├── README.md                # This manual
└── .env.example             # Configuration template
```

---

## 3. Quick Start & Execution Guide

### Prerequisites
- Python 3.10+ (with `uv` or `pip`)
- Node.js 18+ and `npm`

### 3.1 Backend Setup
```bash
# 1. Navigate to the project root
cd /home/kalpesh/.gemini/antigravity/scratch/cultural-rag

# 2. Activate virtual environment
source .venv/bin/activate

# 3. Configure environment variables
cp .env.example .env
# Edit .env to set your GEMINI_API_KEY (supports free tier models e.g. gemini-2.5-flash)

# 4. Run Knowledge Base Document Ingestion Pipeline
python3 -c "from backend.knowledge_base.ingestion import IngestionPipeline; pipeline = IngestionPipeline(); print(pipeline.run())"

# 5. Launch FastAPI Backend Server (Runs on http://localhost:8000)
uvicorn backend.app:app --host 0.0.0.0 --port 8000 --reload
```

### 3.2 Frontend Dashboard Setup
```bash
# In a separate terminal:
cd /home/kalpesh/.gemini/antigravity/scratch/cultural-rag/frontend

# Install dependencies (already installed)
npm install

# Start the Next.js development server (Runs on http://localhost:3000)
npm run dev
```

Open `http://localhost:3000` in your browser to interact with the full research dashboard.

---

## 4. Running Automated Tests

```bash
# Run backend test suite
pytest tests/ -v
```

---

## 5. Scientific Citation & Disclosures

If referencing this research prototype:
```bibtex
@inproceedings{cultural_rag_2026,
  title={CULTURAL-RAG: A Retrieval-Augmented Framework for Detecting and Mitigating Implicit Socio-Cultural Bias in Large Language Models in the Indian Context},
  author={Shaikh, Mehran and Murthy, Pradyumna and Shah, Aatif and Surve, Kalpesh},
  booktitle={21st Aavishkar Inter-Collegiate Research Convention},
  organization={Department of Students' Development, University of Mumbai},
  year={2026}
}
```

*Ethical Disclosure*: Cultural-RAG is a research prototype for bias detection and mitigation, not a certified legal compliance system.
