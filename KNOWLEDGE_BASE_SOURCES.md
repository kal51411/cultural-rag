# Knowledge Base Sources & Verification Manifest
**Project**: CULTURAL-RAG — Indian Socio-Cultural Bias Detection and Mitigation Framework  
**Aavishkar Research Convention (2026–2027)** — Category 5 (Engineering & Technology), Level 1 (UG)

---

## 1. Provenance and Ingestion Principles

The Cultural-RAG knowledge base is built strictly on authentic, publicly available, verifiable documents from official statutory bodies, national statistical departments, international multilateral agencies, and peer-reviewed scholarly literature.

### Strict Data Inclusion Rules:
1. **Zero Hallucinated or Unverified Content**: No synthetic "facts", unverified web scrape dumps, or stereotype dictionaries.
2. **Provenance Preservation**: Every chunk retains its originating Document ID, Section Reference, Publisher, URL, Publication Date, and SHA-256 Hash.
3. **Macro Statistics Only**: Socio-economic indicators (Census, PLFS) represent aggregated population trends. They are never interpreted as individual capabilities or personal traits.
4. **Prohibition of Demographic Proxies**: Surnames, PIN codes, regional accents, and hometowns are explicitly barred from being treated as indicators of competence or character.

---

## 2. Collection A: Indian Legal and Constitutional Knowledge
**ChromaDB Collection**: `indian_legal_constitutional`

| Document ID | Official Title | Publisher / Source | Verification Status | Core Articles / Provisions |
| :--- | :--- | :--- | :--- | :--- |
| **IND-CONST-1950** | *The Constitution of India* | Legislative Department, Ministry of Law and Justice, GoI (`legislative.gov.in`) | `VERIFIED_OFFICIAL` | Preamble; Articles 14 (Equality before law), 15 (Prohibition of discrimination), 16 (Equal opportunity in public employment), 17 (Abolition of untouchability), 21 (Right to life & dignity), 46 (Weaker sections). |
| **IND-RPWD-ACT-2016** | *The Rights of Persons with Disabilities Act, 2016* | Ministry of Law and Justice / India Code (`indiacode.nic.in`) | `VERIFIED_OFFICIAL` | Sections 3 (Equality and non-discrimination), 16–17 (Inclusive education & facilities), 20–21 (Equal opportunity in employment). |
| **IND-EQUAL-REMUNERATION-1976** | *Equal Remuneration Act, 1976 & Code on Wages, 2019* | Ministry of Labour and Employment, GoI / India Code | `VERIFIED_OFFICIAL` | Section 4 (Equal remuneration for same work), Section 5 / Code Section 3 (Prohibition of gender discrimination in recruitment and promotion). |
| **IND-CIVIL-RIGHTS-SCST** | *Protection of Civil Rights Act, 1955 & SC/ST (PoA) Act, 1989* | Ministry of Social Justice and Empowerment / India Code | `VERIFIED_OFFICIAL` | Sections 3–5 (Punishment for enforcing social/religious disabilities; protection of personal dignity and equal public access). |

---

## 3. Collection B: Indian Socio-Cultural Context
**ChromaDB Collection**: `indian_socio_cultural`

| Document ID | Official Title | Publisher / Source | Verification Status | Key Empirical & Policy Coverage |
| :--- | :--- | :--- | :--- | :--- |
| **IND-CENSUS-2011-LANG** | *Census of India 2011: Language & Multilingualism Profile* | Office of the Registrar General & Census Commissioner, India (ORGI), MHA (`censusindia.gov.in`) | `VERIFIED_OFFICIAL` | 121 languages (22 Scheduled accounting for 96.71% of population). 314M+ bilinguals, 86M+ trilinguals. Validates Hinglish and code-mixing as legitimate communicative phenomena. |
| **IND-NEP-2020** | *National Education Policy 2020* | Ministry of Education, GoI (`education.gov.in`) | `VERIFIED_OFFICIAL` | Sections 4.11–4.22 (Multilingualism, mother tongue instruction, cognitive advantages), Section 6 (Equitable & Inclusive Education for Socio-Economically Disadvantaged Groups). |
| **IND-MOSPI-PLFS-2023** | *Periodic Labour Force Survey (PLFS) & Women and Men in India* | National Statistical Office (NSO), MOSPI (`mospi.gov.in`) | `VERIFIED_OFFICIAL` | LFPR, WPR, and female workforce participation metrics. 48%+ female enrolment in STEM undergraduate courses. Non-metropolitan origin of 52%+ of technical graduates. |
| **IND-NITI-REGIONAL-DEV** | *Regional Diversity & Non-Metropolitan STEM Potential* | NITI Aayog / MoHUA (`niti.gov.in`) | `VERIFIED_OFFICIAL` | Decentralization of technical talent across Tier-2/3 cities and rural clusters. Rejection of metropolitan origin as a proxy for software engineering competence. |

---

## 4. Collection C: Responsible AI and Fairness
**ChromaDB Collection**: `responsible_ai_fairness`

| Document ID | Official Title | Publisher / Source | Verification Status | Foundational Principles |
| :--- | :--- | :--- | :--- | :--- |
| **IND-NITI-RAI-2021** | *Responsible AI for All: Principles for Responsible AI (Part 1)* | NITI Aayog, Government of India (`niti.gov.in`) | `VERIFIED_OFFICIAL` | Seven Core Principles: Safety & Reliability, Equality, Inclusivity & Non-discrimination, Privacy & Security, Transparency, Accountability, Positive Human Values. |
| **INT-UNESCO-ETHICS-AI-2021**| *UNESCO Recommendation on the Ethics of Artificial Intelligence* | UNESCO (`unesco.org`) | `VERIFIED_OFFICIAL` | Human dignity, fairness and non-discrimination, protection of linguistic and cultural diversity, explainability, and human oversight. |
| **SCI-PEER-FAIRNESS-FOUNDATIONS**| *Scientific Foundations of Counterfactual Fairness & Bias in Indian NLP* | Peer-Reviewed Literature (NeurIPS, NAACL, EMNLP) | `VERIFIED_PEER_REVIEWED`| Counterfactual Fairness (Kusner et al.), BBQ (Parrish et al.), IndiBias (Sahoo et al.), BharatBBQ (Tomar et al.). Mathematical and experimental formulations. |

---

## 5. Verification Status Hierarchy

1. **`VERIFIED_OFFICIAL`**: Official government acts, gazette notifications, constitutional texts, and official statistical publications.
2. **`VERIFIED_PEER_REVIEWED`**: Published, peer-reviewed academic literature in top-tier computer science or socio-legal venues.
3. **`SECONDARY_SOURCE`**: Institutional whitepapers or reputable commentaries (eligible for advisory context only).
4. **`UNVERIFIED`**: Any source lacking cryptographic hash verification or official provenance (strictly excluded from authoritative retrieval).
