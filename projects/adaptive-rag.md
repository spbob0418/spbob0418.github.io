# Adaptive Search & Self-Correcting RAG

**Project Links**

- [Project paper (PDF)](../assets/projects/safe-rag/manuscript.pdf)

**Keywords**  
#LLM #RAG #SelfCorrection 

---

## 01 — Overview

![SAFE-RAG routes each query through a confidence-aware retrieval strategy, generates a draft, and checks whether to return the answer or retry. Adapted from Figure 1.](../assets/projects/safe-rag/overview.gif)

- **SAFE-RAG decides how much evidence a question needs before retrieval and revisits that decision after generating a draft.**
- A lightweight Query Performance Predictor (QPP) selects the initial strategy, and a feedback module checks the answer.

---

## 02 — Problem

- Standard RAG retrieves a fixed number of passages for every query, even when the model can answer a simple question directly.
- For a complex question, the same fixed budget can leave the model with too little relevant evidence to answer accurately.

---

## 03 — Solution

- **Predict.** 
  A 250M-parameter FLAN-T5 model selects whether to retrieve, which retriever to use, how many passages to fetch, and whether to rerank them.
- **Adjust.** 
  When prediction confidence is low, a conservative fallback changes one decision, such as enabling retrieval or switching from sparse to dense retrieval.
- **Self-correct.** 
  The feedback module checks relevance, utility, and generation confidence, then revises the retrieval strategy and regenerates the answer when needed.

---

## 04 — Result

- On **Natural Questions** with FLAN-T5-XL (3B), SAFE-RAG reaches **48.76 F1**, up from **37.92** with standard RAG.
- Adaptive-RAG scores 47.30 F1 but leads on exact match (37.80 vs. 33.57).
- Removing the feedback module drops SAFE-RAG from **48.76 to 29.79 F1** in the same setting.
