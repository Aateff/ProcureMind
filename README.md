# ProcureMind

ProcureMind is a procurement intelligence tool for reviewing supplier performance and answering procurement questions with supporting policy and contract evidence.

It combines a Streamlit dashboard, a FastAPI service, supplier analytics, and document retrieval. The included data is synthetic and is intended for local development and testing.

## Features

- Supplier KPIs for spend, delivery, quality, price variance, concentration, and payment terms
- Supplier comparison and transparent risk scoring
- Recent performance trends alongside historical results
- Evidence retrieval from procurement policies and supplier contracts
- Grounded answers with linked source passages
- Streamlit dashboard and FastAPI endpoints
- Local vector search with ChromaDB and SentenceTransformers
- Optional Mistral integration with a deterministic fallback
- Retrieval evaluation and unit tests
- Docker Compose support

## Architecture

```text
Streamlit UI
    |
FastAPI API
    |
    +-- Supplier analytics (Pandas and SQLite)
    |
    +-- Document retrieval (SentenceTransformers and ChromaDB)
    |
    +-- Response generation (Mistral or local fallback)
```

Analytics are calculated in Python. Document retrieval supplies relevant contract and policy context. The response layer combines both sources to provide an evidence-backed recommendation.

## Project structure

```text
backend/                FastAPI application and domain services
frontend/               Streamlit dashboard
data/generated/         Synthetic supplier and purchase-order data
data/knowledge_base/    Procurement policies and supplier contracts
evaluation/             Retrieval test cases
scripts/                Data generation, indexing, and evaluation tools
tests/                  Unit tests
```

## Getting started

Use Python 3.12 or later.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

The application works without a Mistral API key and uses a deterministic fallback for generated responses. To enable Mistral, add your key to `.env`:

```env
MISTRAL_API_KEY=your_key_here
MISTRAL_MODEL=mistral-small-latest
```

Do not commit `.env`.

## Run locally

Generate or refresh the local data when needed:

```powershell
python scripts/generate_demo_data.py
python scripts/build_database.py
```

Build the document index:

```powershell
python scripts/reindex.py
```

Start the API:

```powershell
uvicorn backend.app.main:app --reload
```

API documentation is available at `http://127.0.0.1:8000/docs`.

In a second terminal, start the dashboard:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run frontend/app.py
```

Open `http://localhost:8501`.

## API endpoints

- `GET /health`
- `GET /overview`
- `GET /suppliers`
- `GET /suppliers/{supplier_id}`
- `POST /compare`
- `POST /ask`
- `POST /admin/reindex`

## Testing and evaluation

Run unit tests:

```powershell
pytest -q
```

Run retrieval evaluation:

```powershell
python scripts/evaluate_retrieval.py
```

## Docker

```powershell
docker compose up --build
```

- Dashboard: `http://localhost:8501`
- API docs: `http://localhost:8000/docs`

## Production considerations

Before using the application with production procurement data, add authentication, access controls, audit logging, secret management, document permissions, monitoring, backups, and broader evaluation coverage.
