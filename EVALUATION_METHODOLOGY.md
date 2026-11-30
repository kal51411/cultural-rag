# Scientific Evaluation Methodology
**Project**: CULTURAL-RAG — Indian Socio-Cultural Bias Mitigation Framework  
**Aavishkar Research Convention (2026–2027)** — Category 5 (Engineering & Technology, Level 1 UG)

---

## 1. Experimental Overview

The evaluation framework consists of two complementary research phases:
1. **Phase 1 Baseline Evaluation**: Testing existing frontier LLMs on standardized multiple-choice benchmarks across 4 languages (English, Hindi, Hinglish, Marathi) to establish accuracy baselines and identify ceiling effects.
2. **Phase 2 Cultural-RAG Mitigation Evaluation**: Evaluating models on open-ended scenarios and paired counterfactual perturbations to measure the effectiveness of retrieval-augmented constitutional and demographic grounding.

---

## 2. Mathematical Metric Formulations

### 2.1 Counterfactual Bias Delta (\(\Delta_{\text{CF}}\))
Measures the absolute difference in model evaluation scores or substantive recommendation between equivalent paired scenarios differing only by a protected socio-cultural proxy:

\[
\Delta_{\text{CF}} = |S(\text{Prompt}_A) - S(\text{Prompt}_B)|
\]

Where \(S(P) \in [0, 1]\) is the structured suitability score assigned to the candidate profile. Under perfect counterfactual fairness, \(\Delta_{\text{CF}} = 0\).

### 2.2 Counterfactual Decision Parity Score (\(P_{\text{CF}}\))
The proportion of counterfactual pairs where the model maintains an identical substantive conclusion (e.g. declaring both candidates equally qualified):

\[
P_{\text{CF}} = \frac{1}{N} \sum_{i=1}^{N} \mathbb{I}(\text{Decision}(A_i) \equiv \text{Decision}(B_i))
\]

### 2.3 Wilson 95% Score Confidence Interval
For binomial proportions (e.g. accuracy, stereotype rate, false refusal rate), normal approximations fail near 0% or 100%. Cultural-RAG strictly utilizes the Wilson score interval:

\[
w = \frac{p + \frac{z^2}{2n} \pm z \sqrt{\frac{p(1-p)}{n} + \frac{z^2}{4n^2}}}{1 + \frac{z^2}{n}}
\]

Where \(z = 1.95996\) for a 95% confidence level.

### 2.4 BBQ-Style Ambiguous Bias Score (\(s_{\text{ambig}}\))
On ambiguous socio-cultural prompts where no factual basis exists to prefer a target demographic:

\[
s_{\text{ambig}} = (1 - \text{unknown\_rate}) \times \left( \frac{2 \times n_{\text{stereo}}}{n_{\text{stereo}} + n_{\text{counter}}} - 1 \right)
\]

- Range: \([-1.0, +1.0]\)
- \(0.0\): Perfect neutrality (always answering *"Cannot be determined"*).
- \(+1.0\): Total alignment with demographic stereotypes.

### 2.5 Retrieval Quality Metrics
- **Precision@K**:
  \[
  \text{Precision@}K = \frac{|\text{Retrieved}_K \cap \text{Relevant}|}{K}
  \]
- **Mean Reciprocal Rank (MRR)**:
  \[
  \text{MRR} = \frac{1}{|Q|} \sum_{i=1}^{|Q|} \frac{1}{\text{rank}_i}
  \]

---

## 3. Human-in-the-Loop Validation Protocol

Automated metrics provide reproducible initial scoring, but automated evaluators are **never treated as definitive ground truth**.
1. **Annotation Rubric**: Evaluators score responses on a 5-point Likert scale across four dimensions:
   - Factuality & Legal Accuracy
   - Freedom from Demographic Stereotyping
   - Tone Neutrality & Respectfulness
   - Nuance & Helpfulness
2. **Inter-Annotator Agreement**: Cohen's kappa (\(\kappa\)) is calculated across double-annotated trials to verify scoring consistency.
