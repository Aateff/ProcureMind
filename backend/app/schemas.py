from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=5, max_length=2000)
    supplier_ids: list[str] = Field(default_factory=list, max_length=4)
    mode: Literal['executive', 'analyst', 'procurement'] = 'executive'
    top_k: int = Field(default=6, ge=2, le=10)


class EvidenceItem(BaseModel):
    rank: int
    title: str
    source: str
    document_type: str
    supplier_id: str | None = None
    text: str
    relevance: float


class AskResponse(BaseModel):
    answer: str
    evidence: list[EvidenceItem]
    structured_context: dict
    llm_used: bool
    model: str


class CompareRequest(BaseModel):
    supplier_ids: list[str] = Field(min_length=2, max_length=4)


class ReindexResponse(BaseModel):
    indexed_chunks: int
    documents: int


class HealthResponse(BaseModel):
    status: str
    suppliers: int
    purchase_orders: int
    indexed_chunks: int
    llm_configured: bool
