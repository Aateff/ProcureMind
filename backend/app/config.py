from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / '.env')


@dataclass(frozen=True)
class Settings:
    root_dir: Path = ROOT_DIR
    data_dir: Path = ROOT_DIR / 'data'
    generated_dir: Path = ROOT_DIR / 'data' / 'generated'
    knowledge_dir: Path = ROOT_DIR / 'data' / 'knowledge_base'
    chroma_dir: Path = ROOT_DIR / 'data' / 'chroma'
    suppliers_csv: Path = ROOT_DIR / 'data' / 'generated' / 'suppliers.csv'
    purchase_orders_csv: Path = ROOT_DIR / 'data' / 'generated' / 'purchase_orders.csv'
    database_path: Path = ROOT_DIR / 'data' / 'generated' / 'procurement.db'
    collection_name: str = os.getenv('CHROMA_COLLECTION', 'procuremind_knowledge')
    embedding_model: str = os.getenv('EMBEDDING_MODEL', 'sentence-transformers/all-MiniLM-L6-v2')
    mistral_api_key: str | None = os.getenv('MISTRAL_API_KEY') or None
    mistral_model: str = os.getenv('MISTRAL_MODEL', 'mistral-small-latest')
    default_top_k: int = int(os.getenv('TOP_K', '6'))
    api_base_url: str = os.getenv('API_BASE_URL', 'http://127.0.0.1:8000')


settings = Settings()
