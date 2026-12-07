# Start here

## Minimum path to a working demo

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python scripts/generate_demo_data.py
python scripts/build_database.py
python scripts/reindex.py
pytest -q
uvicorn backend.app.main:app --reload
```

Open a second terminal:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run frontend/app.py
```

Then open `http://localhost:8501`.

## First three things to demonstrate

1. **Supplier 360 → Atlas Components**: show recent deterioration and deterministic risk flags.
2. **Decision Copilot → Atlas allocation**: show KPI context + retrieved contract/policy evidence + cited recommendation.
3. **Decision Copilot → Reliability vs price**: compare Nova and Meridian and explain why lowest price is not always the best business decision.

## Do not claim

- that the synthetic suppliers are real companies;
- that the project is production-ready;
- that retrieval relevance is probability of correctness;
- that RAG eliminates hallucination;
- that the LLM calculates the KPIs.

The professional story is stronger when you can state the limitations clearly.
