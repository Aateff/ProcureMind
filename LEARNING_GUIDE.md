# ProcureMind learning guide

Use this order to understand the project well enough to defend it in an interview.

## 1. Understand the business problem

You are not building a chatbot. You are building a procurement decision-support system.

The problem has two data types:
- structured transactions: prices, delivery dates, quantities, defects;
- unstructured documents: contracts, policies, procedures, risk guidance.

The application combines them without asking the LLM to perform arithmetic.

## 2. Read the data generator

File: `scripts/generate_demo_data.py`

Know why the data is synthetic and why the patterns are deliberate. Find the code that makes Atlas deteriorate after June 2026. Find the code that makes Meridian reliable but more expensive.

Be able to answer: “Why did you generate synthetic data instead of downloading a random dataset?”

Good answer: you wanted controlled, reproducible business scenarios where you knew the ground truth and could test whether the analytics and retrieval behaved correctly.

## 3. Read the analytics layer

File: `backend/app/services/analytics.py`

Trace `supplier_metrics('SUP-001')`.

Understand:
- how on-time delivery is calculated;
- how defect rate is calculated;
- why recent 90-day performance is separated from historical performance;
- how category spend share is calculated;
- why the backend calculates these values rather than Mistral.

## 4. Read the score

File: `backend/app/services/scoring.py`

The score is intentionally interpretable. It is not machine learning.

Be able to explain the trade-off: a transparent weighted score is easier to audit and defend than an opaque predictive model when the immediate task is supplier prioritisation.

## 5. Read the knowledge base

Folder: `data/knowledge_base/`

Know the difference between:
- global policy documents;
- supplier-specific contracts.

Open Atlas's contract and the general procurement policy. These are the two most useful documents for the main demo.

## 6. Understand chunking

File: `backend/app/services/chunking.py`

A long document is broken into smaller passages because retrieval should return the relevant part, not send every document to the LLM every time.

Overlap preserves context across boundaries.

## 7. Understand embeddings

File: `backend/app/services/retrieval.py`

An embedding is a vector representation of text. Semantically related text is placed closer together in vector space.

Documents are embedded once during indexing. The user question is embedded at query time. Chroma returns the nearest chunks.

Do not say an embedding “understands like a human.” Say it captures semantic relationships useful for similarity search.

## 8. Understand ChromaDB

Chroma stores:
- chunk ID;
- text;
- metadata;
- embedding vector.

The project uses a persistent local client and cosine distance.

Supplier context is used to retrieve global documents plus supplier-specific evidence.

## 9. Understand RAG

File: `backend/app/services/rag.py`

RAG is not training or fine-tuning Mistral.

The flow is:
question -> retrieve evidence -> build prompt -> generate answer.

The model gets the calculated supplier metrics plus the retrieved passages.

## 10. Understand the LLM guardrails

File: `backend/app/services/llm.py`

The system prompt tells Mistral to:
- use only supplied analytics and evidence;
- cite evidence IDs;
- separate facts from assumptions;
- flag missing evidence;
- not invent supplier facts.

Know that prompts reduce risk but do not guarantee correctness.

## 11. Understand fallback mode

If there is no Mistral API key, the app still:
- calculates all analytics;
- retrieves evidence;
- returns a deterministic summary.

This makes the demo resilient and proves the product is not just an API wrapper.

## 12. Understand the API

File: `backend/app/main.py`

Why FastAPI?
- separates UI from application logic;
- gives typed request/response validation;
- exposes interactive API docs;
- lets another frontend or business system reuse the backend.

## 13. Understand the UI

File: `frontend/app.py`

The five workspaces are:
1. Executive Overview
2. Supplier 360
3. Decision Copilot
4. Supplier Comparison
5. Architecture & Evaluation

Each demonstrates a different capability.

## 14. Understand evaluation

File: `scripts/evaluate_retrieval.py`

The gold set checks whether expected documents are retrieved in Top-1, Top-3 or Top-5.

This evaluates retrieval separately from generation.

For answer quality, you would additionally evaluate groundedness, citation correctness, usefulness and human acceptance.

## 15. Production limitations

Never call this production-ready.

Know at least these missing pieces:
- authentication and RBAC;
- document access control;
- audit logging;
- secret management;
- monitoring;
- confidential-data controls;
- larger evaluation sets;
- CI/CD;
- managed database/vector infrastructure;
- backup/recovery.

## 16. Questions you should be able to answer

- Why RAG instead of fine-tuning?
- Why not just use keyword search?
- Why ChromaDB?
- Why SentenceTransformers?
- Why FastAPI when Streamlit could call Python directly?
- What does cosine similarity mean?
- Does RAG eliminate hallucination?
- Why not let the LLM calculate KPIs?
- How would you evaluate retrieval?
- What happens if the relevant document is not retrieved?
- How would this move from SQLite/CSV to PostgreSQL?
- How would you secure confidential contracts?
- How would you handle 100,000 documents?
- How would you improve retrieval quality?

If you can answer those comfortably, you understand the project rather than merely running it.
