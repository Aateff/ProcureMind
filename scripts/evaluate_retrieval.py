from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.services.retrieval import get_vector_store

CASES = ROOT / 'evaluation' / 'retrieval_cases.json'


def main() -> None:
    cases = json.loads(CASES.read_text(encoding='utf-8'))
    store = get_vector_store()
    if store.count() == 0:
        store.rebuild()

    top1 = top3 = top5 = 0
    for case in cases:
        hits = store.search(
            case['question'],
            supplier_ids=case.get('supplier_ids', []),
            top_k=5,
        )
        sources = [h['metadata']['source'] for h in hits]
        expected = set(case['expected_sources'])
        top1 += int(bool(sources[:1] and expected.intersection(sources[:1])))
        top3 += int(bool(expected.intersection(sources[:3])))
        top5 += int(bool(expected.intersection(sources[:5])))
        print(f"\n{case['question']}\n  expected={sorted(expected)}\n  retrieved={sources}")

    n = len(cases)
    print('\nRetrieval evaluation')
    print(f'Top-1 hit rate: {top1/n:.1%}')
    print(f'Top-3 hit rate: {top3/n:.1%}')
    print(f'Top-5 hit rate: {top5/n:.1%}')


if __name__ == '__main__':
    main()
