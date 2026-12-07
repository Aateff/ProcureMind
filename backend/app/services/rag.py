from __future__ import annotations

from backend.app.services.analytics import structured_context
from backend.app.services.llm import generate_answer
from backend.app.services.retrieval import get_vector_store


def answer_question(question: str, supplier_ids: list[str], mode: str, top_k: int) -> dict:
    structured = structured_context(supplier_ids)
    store = get_vector_store()
    evidence = store.search(question, supplier_ids=supplier_ids, top_k=top_k)
    answer, llm_used, model = generate_answer(question, mode, structured, evidence)

    formatted_evidence = []
    for rank, hit in enumerate(evidence, start=1):
        meta = hit['metadata']
        formatted_evidence.append({
            'rank': rank,
            'title': meta.get('title', 'Source'),
            'source': meta.get('source', ''),
            'document_type': meta.get('document_type', 'reference'),
            'supplier_id': meta.get('supplier_id') or None,
            'text': hit['text'],
            'relevance': hit['relevance'],
        })

    return {
        'answer': answer,
        'evidence': formatted_evidence,
        'structured_context': structured,
        'llm_used': llm_used,
        'model': model,
    }
