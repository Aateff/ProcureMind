# ProcureMind

**Procurement Intelligence & Supplier Decision Support**

ProcureMind is a portfolio-grade Business Analytics + RAG application that combines **deterministic supplier analytics** with **retrieval-augmented generation**. It answers procurement questions using calculated KPIs plus evidence retrieved from procurement policies, quality rules, approval procedures, risk guidance and supplier contracts.

The central design rule is simple:

> **Python calculates. Retrieval finds evidence. The LLM interprets. A human decides.**

This keeps the numerical layer auditable while still using generative AI where it is useful: explaining trade-offs, connecting structured data to unstructured documents, and producing a decision memo.

---

## 1. What the project demonstrates

- Python / Pandas analytics over 1,900 synthetic purchase orders
- SQLite relational data layer with indexed supplier/order tables
- Transparent supplier scoring and risk flags
- Historical vs recent performance analysis
- Streamlit executive dashboard
- FastAPI backend with interactive `/docs`
- SentenceTransformer embeddings
- ChromaDB persistent vector search
- Mistral grounded generation
- Supplier-specific and global document retrieval
- Visible evidence and citations
- Deterministic no-API-key fallback
- Retrieval evaluation with a gold question set
- Unit tests for calculations and text processing
- Docker / Compose configuration for reproducible deployment

The dataset is **synthetic by design**. It contains controlled business patterns that make the demo useful without pretending to use confidential company data.

---

## 2. Demo business problem

Procurement analysts have two different information problems:

1. **Structured data** — purchase orders, prices, delivery dates, quantities and defects.
2. **Unstructured knowledge** — supplier contracts, procurement policy, approval rules and quality requirements.

A conventional dashboard handles the first well but cannot easily reason over the second. A generic chatbot can talk about documents but should not be trusted to calculate supplier KPIs.

ProcureMind combines both.

Example question:

> Atlas Components has received substantial volume historically. Should we increase its allocation next quarter, and what evidence supports the decision?

The application:

1. Calculates Atlas's performance from purchase-order data.
2. Detects recent delivery and quality deterioration.
3. Retrieves Atlas's contract plus relevant procurement/quality policies.
4. Gives Mistral the calculated facts and retrieved passages.
5. Generates an evidence-cited recommendation.
6. Exposes every retrieved passage to the user.

---

## 3. Architecture

```text
                           USER
                            │
                            ▼
                     Streamlit UI
                            │
                            ▼
                       FastAPI API
                            │
             ┌──────────────┴──────────────┐
             │                             │
             ▼                             ▼
   STRUCTURED ANALYTICS                RAG PIPELINE
             │                             │
 purchase_orders.csv                 policies/contracts
             │                             │
           Pandas                        chunking
             │                             │
   deterministic KPIs             SentenceTransformer
             │                           embeddings
   transparent score                      │
             │                         ChromaDB
             │                             │
             └──────────────┬──────────────┘
                            ▼
                     grounded prompt
                            │
                            ▼
                         Mistral
                            │
                            ▼
             recommendation + citations
```

### Why this architecture matters

The LLM never calculates on-time delivery, defect rate or supplier score. Those values are calculated by Python and supplied to the model as structured context. This prevents a language model from becoming the source of truth for numerical analytics.

RAG does not retrain the LLM. Documents are chunked, embedded and stored separately. At question time the query is embedded, semantically similar passages are retrieved, and only relevant evidence is added to the prompt.

---

## 4. Project structure

```text
procuremind/
├── backend/
│   └── app/
│       ├── main.py                # FastAPI routes
│       ├── config.py              # paths/environment
│       ├── schemas.py             # Pydantic request/response models
│       └── services/
│           ├── analytics.py       # supplier KPIs and comparison
│           ├── scoring.py         # transparent supplier score
│           ├── chunking.py        # document chunking
│           ├── documents.py       # knowledge-base loader
│           ├── retrieval.py       # embeddings + ChromaDB
│           ├── llm.py             # Mistral + fallback
│           └── rag.py             # orchestration
├── frontend/
│   └── app.py                     # Streamlit application
├── data/
│   ├── generated/
│   │   ├── suppliers.csv
│   │   └── purchase_orders.csv
│   └── knowledge_base/
│       ├── procurement policy
│       ├── evaluation framework
│       ├── quality rules
│       ├── approval matrix
│       ├── risk guide
│       ├── AI governance
│       └── supplier contracts
├── evaluation/
│   └── retrieval_cases.json       # gold retrieval questions
├── scripts/
│   ├── generate_demo_data.py
│   ├── build_database.py
│   ├── reindex.py
│   └── evaluate_retrieval.py
├── tests/
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

---

## 5. Quick start — Windows / PowerShell

Use **Python 3.12** for the smoothest setup.

### Step 1 — open the folder

```powershell
cd C:\path\to\procuremind
```

### Step 2 — create a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation for the current session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Step 3 — install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The first SentenceTransformer use can download its embedding model.

### Step 4 — create the environment file

```powershell
Copy-Item .env.example .env
```

The project works without a Mistral key using deterministic fallback mode. For full generative output, edit `.env`:

```env
MISTRAL_API_KEY=your_key_here
MISTRAL_MODEL=mistral-small-latest
```

Never commit `.env`.

### Step 5 — regenerate demo data if needed

The generated CSV files and local SQLite database are already included, but the data is reproducible:

```powershell
python scripts/generate_demo_data.py
python scripts/build_database.py
```

The generator uses a fixed seed, so the business patterns are repeatable.

### Step 6 — build the vector index

```powershell
python scripts/reindex.py
```

This performs:

```text
Markdown documents
   ↓
frontmatter parsing
   ↓
chunking
   ↓
SentenceTransformer embeddings
   ↓
ChromaDB persistent collection
```

### Step 7 — start FastAPI

```powershell
uvicorn backend.app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

Useful endpoints:

- `GET /health`
- `GET /overview`
- `GET /suppliers`
- `GET /suppliers/{supplier_id}`
- `POST /compare`
- `POST /ask`
- `POST /admin/reindex`

### Step 8 — start Streamlit

Keep FastAPI open and start a **second terminal**:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run frontend/app.py
```

Open:

```text
http://localhost:8501
```

---

## 6. The demo data story

The synthetic data contains 12 suppliers and 1,900 purchase orders across 2025–2026.

The generator intentionally creates several different analytical stories:

### Atlas Components
Historically reasonable, then delivery and quality deteriorate from June 2026 onward. This demonstrates why recent trends can matter more than a long-run average.

### Nova Industrial
Commercially attractive, but weaker delivery and quality. This supports a **price vs operating-risk** discussion.

### Meridian Components
Higher-priced but highly reliable. This demonstrates total-cost-of-ownership reasoning instead of automatically choosing the cheapest supplier.

### PackRight
Recent delivery deterioration plus category concentration. This demonstrates that supplier risk is not captured by one performance score.

These patterns are intentionally synthetic and reproducible; they are not presented as real company events.

---

## 7. Supplier analytics

For each supplier the backend calculates:

- total procurement spend
- number of orders
- overall on-time delivery
- latest 90-day on-time delivery
- previous 90-day on-time delivery
- delivery trend in percentage points
- average lateness when late
- overall defect rate
- latest 90-day defect rate
- price variance vs contract baseline
- category spend share
- expedited-order rate
- average payment days

### Transparent supplier score

The score is not machine learning. It is an intentionally interpretable decision-support score:

```text
40% delivery
30% quality
20% price discipline
10% recent delivery trend
```

Delivery and quality blend:

```text
65% historical performance
35% latest 90 days
```

This prevents old history from completely masking recent deterioration while still avoiding an overreaction to a very small recent window.

The application also shows separate policy flags. A composite score never hides a contract breach or concentration warning.

---

## 8. RAG pipeline

### Ingestion

```text
Document
   ↓
clean text
   ↓
paragraph-aware chunks
   ↓
embedding vector
   ↓
ChromaDB
```

### Question-time retrieval

```text
Question
   ↓
query embedding
   ↓
cosine similarity search
   ↓
Top-K passages
   ↓
structured analytics + passages
   ↓
Mistral
```

Supplier-specific context is supported. When Atlas is selected, the retriever searches both global policy documents and Atlas-specific contract evidence.

### Evidence IDs

Retrieved passages are labelled `[S1]`, `[S2]`, etc. The system prompt tells the model to cite these identifiers. The interface exposes the underlying passages in expandable evidence cards.

A displayed retrieval relevance value is **vector similarity**, not a calibrated confidence that the answer is correct.

---

## 9. Recommended demo sequence

### Demo A — dashboard / anomaly discovery

Open **Supplier 360 → Atlas Components**.

Show:

- historical on-time rate
- latest 90-day rate
- recent defect rate
- risk flags
- delivery and quality trend charts

Explain:

> “The analytical layer identifies the change. I don't ask the LLM to calculate any of these KPIs.”

### Demo B — grounded decision

Open **Decision Copilot** and use **Atlas allocation**.

The system should combine numerical deterioration with Atlas's contract and general procurement policy.

Then expand `[S1]` / `[S2]` to show that the supporting text really exists.

### Demo C — price vs reliability

Use **Reliability vs price** with Nova and Meridian.

Explain:

> “This is where the system becomes decision support rather than a dashboard. The cheapest supplier is not automatically the best supplier if the business objective prioritises delivery reliability.”

### Demo D — graceful degradation

If the Mistral API is unavailable, the application still calculates KPIs, retrieves evidence, and generates a deterministic fallback summary.

That is an intentional resilience feature, not an error page.

---

## 10. Retrieval evaluation

Run:

```powershell
python scripts/evaluate_retrieval.py
```

The evaluation file contains questions with expected source documents. The script reports:

- Top-1 hit rate
- Top-3 hit rate
- Top-5 hit rate

This is more meaningful than saying “the RAG seems to work.”

For a larger production system, expand this into a representative evaluation dataset and measure retrieval separately from answer quality.

---

## 11. Automated tests

Run:

```powershell
pytest -q
```

The current deterministic tests cover:

- document chunking
- frontmatter metadata parsing
- scoring behavior
- Atlas's expected synthetic deterioration
- supplier comparison logic

The project should not pretend conventional unit tests are sufficient for a generative system. Retrieval and generation require separate evaluation.

---

## 12. Example API request

```json
POST /ask
{
  "question": "Should we increase Atlas Components allocation next quarter?",
  "supplier_ids": ["SUP-001"],
  "mode": "executive",
  "top_k": 6
}
```

The response contains:

```text
answer
retrieved evidence
structured analytics given to the model
whether Mistral was used
model identifier
```

This is useful when another application needs the same decision-support backend without Streamlit.

---

## 13. Why FastAPI and Streamlit are separated

Putting analytics, retrieval, AI and UI into one Streamlit script is convenient for a tiny prototype but tightly couples the application.

Here:

```text
Streamlit → FastAPI → domain services
```

A future web app, ERP plugin or internal service could reuse the same API without rewriting the analytics/RAG layer.

---

## 14. Why RAG rather than fine-tuning

The problem is not primarily “teach the model a new style.” The problem is “answer using documents that can change.”

Supplier contracts, policies and procedures are better treated as external knowledge that can be re-indexed. RAG lets the application update those documents without retraining the language model and lets the user inspect which evidence was retrieved.

---

## 15. Important limitations

This is a professional **prototype**, not a production procurement platform.

Before production deployment, add:

- company authentication
- role-based access control
- supplier/document permissions
- audit logs
- encrypted secret management
- document versioning
- monitoring and alerting
- cost/latency telemetry
- confidential-data/PII controls
- input/output validation
- larger evaluation datasets
- CI/CD
- database backup and recovery
- formal user acceptance testing

A good technical discussion should acknowledge these limits rather than claiming the prototype is enterprise-ready.

---

## 16. Docker option

After creating `.env`:

```powershell
docker compose up --build
```

Then:

- UI: `http://localhost:8501`
- API docs: `http://localhost:8000/docs`

For the interview, the local Python setup is simpler and easier to debug. Docker is included to demonstrate a clean deployment path, not because it is required for the demo.

---

## 17. Interview explanation in one sentence

> “ProcureMind explores how generative AI can complement traditional business analytics: Python calculates supplier performance, RAG retrieves the relevant contracts and procurement rules, and Mistral uses both to produce a grounded decision-support recommendation whose evidence the user can inspect.”

That is the core of the project.
