from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.app.config import settings
from backend.app.schemas import AskRequest, AskResponse, CompareRequest, HealthResponse, ReindexResponse
from backend.app.services.analytics import (
    compare_suppliers,
    list_suppliers,
    load_data,
    overview,
    supplier_metrics,
    supplier_trend,
)
from backend.app.services.rag import answer_question
from backend.app.services.retrieval import get_vector_store


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Fail fast if demo data has not been generated.
    load_data()
    store = get_vector_store()
    if store.count() == 0:
        store.rebuild()
    yield


app = FastAPI(
    title='ProcureMind API',
    version='1.0.0',
    description='Procurement intelligence, supplier analytics and grounded AI decision support.',
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:8501', 'http://127.0.0.1:8501'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


@app.get('/health', response_model=HealthResponse)
def health():
    suppliers, orders = load_data()
    return {
        'status': 'ok',
        'suppliers': len(suppliers),
        'purchase_orders': len(orders),
        'indexed_chunks': get_vector_store().count(),
        'llm_configured': bool(settings.mistral_api_key),
    }


@app.get('/overview')
def get_overview():
    return overview()


@app.get('/suppliers')
def get_suppliers():
    return list_suppliers()


@app.get('/suppliers/{supplier_id}')
def get_supplier(supplier_id: str):
    try:
        return {
            'metrics': supplier_metrics(supplier_id),
            'trend': supplier_trend(supplier_id),
        }
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post('/compare')
def compare(request: CompareRequest):
    try:
        return compare_suppliers(request.supplier_ids)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post('/ask', response_model=AskResponse)
def ask(request: AskRequest):
    try:
        return answer_question(
            question=request.question,
            supplier_ids=request.supplier_ids,
            mode=request.mode,
            top_k=request.top_k,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post('/admin/reindex', response_model=ReindexResponse)
def reindex():
    return get_vector_store().rebuild()
