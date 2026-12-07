from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.services.retrieval import get_vector_store

if __name__ == '__main__':
    print(get_vector_store().rebuild())
