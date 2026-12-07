from __future__ import annotations

from functools import lru_cache

from backend.app.config import settings
from backend.app.services.documents import load_knowledge_documents


@lru_cache(maxsize=1)
def _embedding_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(settings.embedding_model)


def _encode_documents(texts: list[str]) -> list[list[float]]:
    model = _embedding_model()
    if hasattr(model, 'encode_document'):
        values = model.encode_document(texts, normalize_embeddings=True)
    else:
        values = model.encode(texts, normalize_embeddings=True)
    return values.tolist()


def _encode_query(text: str) -> list[float]:
    model = _embedding_model()
    if hasattr(model, 'encode_query'):
        values = model.encode_query([text], normalize_embeddings=True)
    else:
        values = model.encode([text], normalize_embeddings=True)
    return values[0].tolist()


class VectorStore:
    def __init__(self) -> None:
        import chromadb
        settings.chroma_dir.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(settings.chroma_dir))
        self.collection = self.client.get_or_create_collection(
            name=settings.collection_name,
            configuration={'hnsw': {'space': 'cosine'}},
        )

    def count(self) -> int:
        return self.collection.count()

    def rebuild(self) -> dict:
        try:
            self.client.delete_collection(settings.collection_name)
        except Exception:
            pass
        self.collection = self.client.get_or_create_collection(
            name=settings.collection_name,
            configuration={'hnsw': {'space': 'cosine'}},
        )
        docs = load_knowledge_documents(settings.knowledge_dir)
        if not docs:
            return {'indexed_chunks': 0, 'documents': 0}
        embeddings = _encode_documents([d['text'] for d in docs])
        self.collection.upsert(
            ids=[d['id'] for d in docs],
            documents=[d['text'] for d in docs],
            metadatas=[d['metadata'] for d in docs],
            embeddings=embeddings,
        )
        unique_sources = len({d['metadata']['source'] for d in docs})
        return {'indexed_chunks': len(docs), 'documents': unique_sources}

    def _query(self, query: str, n_results: int, where: dict | None = None) -> list[dict]:
        if self.count() == 0:
            self.rebuild()
        result = self.collection.query(
            query_embeddings=[_encode_query(query)],
            n_results=min(n_results, max(self.count(), 1)),
            where=where,
            include=['documents', 'metadatas', 'distances'],
        )
        hits = []
        ids = result.get('ids', [[]])[0]
        docs = result.get('documents', [[]])[0]
        metas = result.get('metadatas', [[]])[0]
        distances = result.get('distances', [[]])[0]
        for item_id, doc, meta, distance in zip(ids, docs, metas, distances):
            similarity = max(0.0, min(1.0, 1.0 - float(distance)))
            hits.append({
                'id': item_id,
                'text': doc,
                'metadata': meta,
                'relevance': round(similarity, 4),
            })
        return hits

    def search(self, query: str, supplier_ids: list[str] | None = None, top_k: int = 6) -> list[dict]:
        supplier_ids = supplier_ids or []
        # Retrieve general policy/context plus supplier-specific documents when a supplier is selected.
        candidate_count = max(top_k, 4)
        hits = self._query(query, candidate_count, where={'scope': 'global'})
        for supplier_id in supplier_ids:
            try:
                hits.extend(self._query(query, 3, where={'supplier_id': supplier_id}))
            except Exception:
                # A supplier can legitimately have no supplier-specific document.
                pass

        dedup: dict[str, dict] = {}
        for hit in hits:
            existing = dedup.get(hit['id'])
            if existing is None or hit['relevance'] > existing['relevance']:
                dedup[hit['id']] = hit
        return sorted(dedup.values(), key=lambda x: x['relevance'], reverse=True)[:top_k]


@lru_cache(maxsize=1)
def get_vector_store() -> VectorStore:
    return VectorStore()
