from __future__ import annotations

import json

from backend.app.config import settings


SYSTEM_PROMPTS = {
    'executive': '''You are ProcureMind, a senior procurement decision-support analyst.\nUse only the supplied structured analytics and retrieved evidence. Never invent supplier facts.\nSeparate facts from assumptions. Cite retrieved evidence with [S1], [S2], etc.\nDo not let a language model replace deterministic KPI calculations.\nReturn concise Markdown with these sections:\n## Executive recommendation\n## What the data says\n## Evidence from policies/contracts\n## Risks and trade-offs\n## Recommended next actions\nIf evidence is insufficient, say exactly what additional information is needed.''',
    'analyst': '''You are ProcureMind in analyst mode. Use only supplied KPI data and retrieved evidence.\nCite sources [S1], [S2], etc. Focus on trends, anomalies, measurement limitations, and what should be validated next.\nReturn Markdown with: Summary, KPI interpretation, Evidence, Data limitations, Next analyses.''',
    'procurement': '''You are ProcureMind in procurement-manager mode. Use only supplied KPI data and retrieved policy/contract evidence.\nCite sources [S1], [S2], etc. Focus on supplier action, negotiation points, corrective actions, allocation decisions, and policy compliance.\nReturn Markdown with: Decision, Supplier performance, Contract/policy evidence, Action plan, Monitoring KPIs.''',
}


def _content_to_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif hasattr(item, 'text'):
                parts.append(str(item.text))
            elif isinstance(item, dict) and 'text' in item:
                parts.append(str(item['text']))
        return '\n'.join(parts)
    return str(content)


def generate_answer(question: str, mode: str, structured: dict, evidence: list[dict]) -> tuple[str, bool, str]:
    evidence_text = '\n\n'.join(
        f"[S{i}] {hit['metadata'].get('title', 'Source')} ({hit['metadata'].get('source', '')})\n{hit['text']}"
        for i, hit in enumerate(evidence, start=1)
    )
    user_prompt = f'''QUESTION\n{question}\n\nSTRUCTURED ANALYTICS (calculated in Python; treat as authoritative for numeric values)\n{json.dumps(structured, indent=2)}\n\nRETRIEVED EVIDENCE\n{evidence_text or 'No relevant document evidence was retrieved.'}\n\nProduce a decision-support response. If the structured data and a document disagree, flag the conflict rather than silently choosing one.'''

    if settings.mistral_api_key:
        try:
            from mistralai import Mistral
            client = Mistral(api_key=settings.mistral_api_key)
            response = client.chat.complete(
                model=settings.mistral_model,
                messages=[
                    {'role': 'system', 'content': SYSTEM_PROMPTS.get(mode, SYSTEM_PROMPTS['executive'])},
                    {'role': 'user', 'content': user_prompt},
                ],
                temperature=0.15,
                max_tokens=1200,
            )
            text = _content_to_text(response.choices[0].message.content)
            return text, True, settings.mistral_model
        except Exception as exc:
            fallback_reason = f'Mistral call failed: {type(exc).__name__}'
    else:
        fallback_reason = 'MISTRAL_API_KEY is not configured'

    return _fallback_answer(question, structured, evidence, fallback_reason), False, 'deterministic-fallback'


def _fallback_answer(question: str, structured: dict, evidence: list[dict], reason: str) -> str:
    selected = structured.get('selected_suppliers') or []
    if selected:
        ranked = sorted(selected, key=lambda x: x['score']['overall_score'], reverse=True)
        best = ranked[0]
        lines = [
            '## Executive recommendation',
            f"Based on the deterministic supplier score, **{best['supplier_name']}** currently ranks highest among the selected supplier(s) at **{best['score']['overall_score']}/100**.",
            '',
            '## What the data says',
        ]
        for m in ranked:
            lines.append(
                f"- **{m['supplier_name']}** — on-time {m['on_time_rate']:.1%}, defect rate {m['defect_rate']:.1%}, "
                f"price variance {m['price_variance_pct']:+.1f}%, score {m['score']['overall_score']}/100 ({m['score']['performance_band']})."
            )
        lines.extend(['', '## Evidence from policies/contracts'])
        for i, hit in enumerate(evidence[:4], start=1):
            excerpt = hit['text'].replace('\n', ' ')[:280]
            lines.append(f"- [S{i}] **{hit['metadata'].get('title', 'Source')}**: {excerpt}…")
        lines.extend([
            '',
            '## Risks and trade-offs',
            '- Review policy breaches and concentration risk before changing allocation.',
            '- Validate any operational explanation with the supplier or procurement owner; the analytics show patterns, not causal proof.',
            '',
            '## Recommended next actions',
            '1. Confirm the business priority (cost, delivery reliability, quality, or resilience).',
            '2. Review the most material risk flags with the supplier owner.',
            '3. Agree a short corrective-action period and measurable thresholds before increasing allocation.',
            '',
            f'> AI generation fallback used because {reason}. Retrieval and KPI calculations remain functional.',
        ])
        return '\n'.join(lines)

    return (
        '## Executive recommendation\n'
        'The application has calculated the portfolio analytics and retrieved relevant evidence, but generative AI is unavailable.\n\n'
        '## Evidence\n' + '\n'.join(
            f"- [S{i}] {hit['metadata'].get('title', 'Source')}: {hit['text'][:260].replace(chr(10), ' ')}…"
            for i, hit in enumerate(evidence[:5], start=1)
        ) + f"\n\n> AI generation fallback used because {reason}."
    )
