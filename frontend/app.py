from __future__ import annotations

import json
import os
from datetime import datetime

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

API = os.getenv('API_BASE_URL', 'http://127.0.0.1:8000')

st.set_page_config(page_title='ProcureMind', page_icon='📦', layout='wide')


def api_get(path: str):
    try:
        response = requests.get(f'{API}{path}', timeout=15)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        st.error(f'Backend unavailable: {exc}')
        st.stop()


def api_post(path: str, payload: dict, timeout: int = 60):
    try:
        response = requests.post(f'{API}{path}', json=payload, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        st.error(f'Backend request failed: {exc}')
        return None


@st.cache_data(ttl=60)
def get_suppliers():
    return api_get('/suppliers')


@st.cache_data(ttl=60)
def get_overview():
    return api_get('/overview')


def money(value: float) -> str:
    if value >= 1_000_000:
        return f'€{value/1_000_000:.2f}M'
    if value >= 1_000:
        return f'€{value/1_000:.1f}K'
    return f'€{value:,.0f}'


def supplier_label_map():
    suppliers = get_suppliers()
    by_label = {f"{x['supplier_name']} · {x['category']}": x['supplier_id'] for x in suppliers}
    by_id = {x['supplier_id']: x for x in suppliers}
    return by_label, by_id


def make_memo(question: str, response: dict) -> str:
    evidence = '\n'.join(
        f"- [S{x['rank']}] {x['title']} ({x['source']}) — relevance {x['relevance']:.0%}"
        for x in response.get('evidence', [])
    )
    return f"""# ProcureMind Decision Memo
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}

## Question
{question}

{response.get('answer', '')}

## Retrieved evidence index
{evidence}

---
Model: {response.get('model')} | Generative AI used: {response.get('llm_used')}
"""


st.title('ProcureMind')
st.caption('Procurement Intelligence & Supplier Decision Support · deterministic analytics + grounded AI')

health = api_get('/health')
with st.sidebar:
    st.subheader('System')
    st.write(f"**API:** {health['status']}")
    st.write(f"**Suppliers:** {health['suppliers']}")
    st.write(f"**Purchase orders:** {health['purchase_orders']:,}")
    st.write(f"**Indexed chunks:** {health['indexed_chunks']}")
    st.write(f"**Mistral:** {'configured' if health['llm_configured'] else 'fallback mode'}")
    st.divider()
    page = st.radio(
        'Workspace',
        ['Executive Overview', 'Supplier 360', 'Decision Copilot', 'Supplier Comparison', 'Architecture & Evaluation'],
        label_visibility='collapsed',
    )

labels, suppliers_by_id = supplier_label_map()

if page == 'Executive Overview':
    overview = get_overview()
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric('Procurement spend', money(overview['total_spend']))
    c2.metric('Purchase orders', f"{overview['orders']:,}")
    c3.metric('On-time delivery', f"{overview['overall_on_time_rate']:.1%}")
    c4.metric('Defect rate', f"{overview['overall_defect_rate']:.2%}")
    c5.metric('Suppliers at risk', overview['at_risk_suppliers'])

    left, right = st.columns([1.1, 1])
    with left:
        st.subheader('Spend by category')
        spend_df = pd.DataFrame([
            {'Category': k, 'Spend': v} for k, v in overview['category_spend'].items()
        ])
        fig = px.bar(spend_df, x='Category', y='Spend', text_auto=True)
        fig.update_layout(showlegend=False, yaxis_title='EUR', xaxis_title='')
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader('Supplier performance')
        rows = []
        for x in get_suppliers():
            rows.append({
                'Supplier': x['supplier_name'],
                'Category': x['category'],
                'Score': x['overall_score'],
                'Band': x['performance_band'],
                'OTD %': x['on_time_rate'] * 100,
                'Defects %': x['defect_rate'] * 100,
                'Spend': x['total_spend'],
            })
        df = pd.DataFrame(rows).sort_values('Score')
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                'OTD %': st.column_config.NumberColumn('OTD %', format='%.1f%%'),
                'Defects %': st.column_config.NumberColumn('Defects %', format='%.2f%%'),
                'Spend': st.column_config.NumberColumn('Spend', format='€%.0f'),
            },
        )

    st.info('Demo insight: Atlas Components has deteriorated recently; Nova is cost-competitive but quality-risky; Meridian is more expensive but highly reliable; PackRight creates a concentration-risk case.')

elif page == 'Supplier 360':
    selected_label = st.selectbox('Supplier', list(labels.keys()), index=list(labels.values()).index('SUP-001'))
    supplier_id = labels[selected_label]
    payload = api_get(f'/suppliers/{supplier_id}')
    m = payload['metrics']

    st.subheader(m['supplier_name'])
    st.caption(f"{m['category']} · {m['country']} · {m['criticality']} supplier")

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric('Performance score', f"{m['score']['overall_score']}/100", m['score']['performance_band'])
    c2.metric('On-time delivery', f"{m['on_time_rate']:.1%}", f"recent {m['recent_on_time_rate']:.1%}")
    c3.metric('Defect rate', f"{m['defect_rate']:.2%}", f"recent {m['recent_defect_rate']:.2%}")
    c4.metric('Total spend', money(m['total_spend']))
    c5.metric('Category share', f"{m['category_spend_share']:.1%}")

    risk_col, score_col = st.columns([1, 1])
    with risk_col:
        st.markdown('### Risk flags')
        if m['score']['risk_flags']:
            for flag in m['score']['risk_flags']:
                st.warning(flag)
        else:
            st.success('No current policy-level risk flags.')
    with score_col:
        st.markdown('### Score components')
        score_df = pd.DataFrame([
            {'Component': k.title(), 'Score': v} for k, v in m['score']['components'].items()
        ])
        fig = px.bar(score_df, x='Score', y='Component', orientation='h', range_x=[0, 100], text='Score')
        fig.update_layout(showlegend=False, xaxis_title='0–100', yaxis_title='')
        st.plotly_chart(fig, use_container_width=True)
        st.caption(m['score']['method'])

    trend = pd.DataFrame(payload['trend'])
    trend['month'] = pd.to_datetime(trend['month'])
    left, right = st.columns(2)
    with left:
        st.markdown('### Delivery performance over time')
        fig = px.line(trend, x='month', y='on_time_rate', markers=True)
        fig.add_hline(y=0.90, line_dash='dash', annotation_text='90% policy target')
        fig.update_yaxes(tickformat='.0%', range=[0.5, 1.02])
        fig.update_layout(xaxis_title='', yaxis_title='On-time delivery')
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.markdown('### Quality trend')
        fig = px.line(trend, x='month', y='defect_rate', markers=True)
        fig.add_hline(y=0.03, line_dash='dash', annotation_text='3% threshold')
        fig.update_yaxes(tickformat='.1%', rangemode='tozero')
        fig.update_layout(xaxis_title='', yaxis_title='Defect rate')
        st.plotly_chart(fig, use_container_width=True)

elif page == 'Decision Copilot':
    st.subheader('Grounded procurement decision support')
    st.caption('The LLM interprets deterministic KPIs and retrieved policy/contract evidence; it does not calculate supplier metrics itself.')

    demo_questions = {
        'Atlas allocation': ('SUP-001', 'Atlas Components has received substantial volume historically. Should we increase its allocation next quarter, and what evidence supports the decision?'),
        'Reliability vs price': ('SUP-002,SUP-003', 'For a reliability-sensitive €50,000 electronic-components order, compare Nova Industrial and Meridian Components. Which supplier is the safer choice and what trade-off are we accepting?'),
        'Corrective action': ('SUP-001', 'Does Atlas Components currently trigger a corrective-action review under our procurement rules? Explain using both KPI data and contract or policy evidence.'),
        'Portfolio governance': ('', 'What are the most important procurement risks visible in the current portfolio, and what should management investigate first?'),
    }

    cols = st.columns(len(demo_questions))
    for col, (label, (_, question)) in zip(cols, demo_questions.items()):
        if col.button(label, use_container_width=True):
            st.session_state['copilot_question'] = question
            st.session_state['demo_key'] = label

    default_ids = []
    demo_key = st.session_state.get('demo_key')
    if demo_key:
        encoded_ids = demo_questions[demo_key][0]
        default_ids = [x for x in encoded_ids.split(',') if x]

    selected_labels = st.multiselect(
        'Supplier context (optional, up to 4)',
        list(labels.keys()),
        default=[k for k, v in labels.items() if v in default_ids],
        max_selections=4,
    )
    selected_ids = [labels[x] for x in selected_labels]

    c1, c2 = st.columns([1, 1])
    mode = c1.selectbox('Response mode', ['executive', 'analyst', 'procurement'])
    top_k = c2.slider('Evidence passages', 3, 10, 6)

    question = st.text_area(
        'Question',
        value=st.session_state.get('copilot_question', 'Should we increase Atlas Components allocation next quarter?'),
        height=120,
    )
    if st.button('Analyze decision', type='primary', use_container_width=True):
        with st.spinner('Calculating supplier context, retrieving evidence and generating analysis…'):
            result = api_post('/ask', {
                'question': question,
                'supplier_ids': selected_ids,
                'mode': mode,
                'top_k': top_k,
            }, timeout=90)
        if result:
            st.session_state['last_result'] = result
            st.session_state['last_question'] = question

    result = st.session_state.get('last_result')
    if result:
        st.divider()
        ai_label = f"Grounded response · {result['model']}" if result['llm_used'] else 'Deterministic fallback response'
        st.caption(ai_label)
        st.markdown(result['answer'])

        st.markdown('### Retrieved evidence')
        for source in result['evidence']:
            with st.expander(f"S{source['rank']} · {source['title']} · relevance {source['relevance']:.0%}"):
                st.caption(f"{source['source']} · {source['document_type']}")
                st.write(source['text'])
                st.caption('Relevance is vector similarity, not probability that the answer is correct.')

        with st.expander('Structured analytics supplied to the model'):
            st.json(result['structured_context'])

        memo = make_memo(st.session_state.get('last_question', question), result)
        st.download_button(
            'Download decision memo (.md)',
            data=memo,
            file_name='procuremind_decision_memo.md',
            mime='text/markdown',
        )

elif page == 'Supplier Comparison':
    st.subheader('Supplier comparison')
    defaults = [k for k, v in labels.items() if v in ['SUP-001', 'SUP-002', 'SUP-003', 'SUP-004']]
    selected_labels = st.multiselect('Select 2–4 suppliers', list(labels.keys()), default=defaults, max_selections=4)
    ids = [labels[x] for x in selected_labels]
    if len(ids) >= 2:
        comparison = api_post('/compare', {'supplier_ids': ids})
        if comparison:
            rows = []
            for m in comparison['suppliers']:
                rows.append({
                    'Supplier': m['supplier_name'],
                    'Score': m['score']['overall_score'],
                    'Band': m['score']['performance_band'],
                    'On-time %': m['on_time_rate'] * 100,
                    'Recent OTD %': m['recent_on_time_rate'] * 100,
                    'Defects %': m['defect_rate'] * 100,
                    'Recent defects %': m['recent_defect_rate'] * 100,
                    'Price variance %': m['price_variance_pct'],
                    'Category share %': m['category_spend_share'] * 100,
                })
            df = pd.DataFrame(rows)
            st.success(f"Transparent score leader: **{comparison['recommended_supplier_name']}** — {comparison['reason']}")
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    'On-time %': st.column_config.NumberColumn(format='%.1f%%'),
                    'Recent OTD %': st.column_config.NumberColumn(format='%.1f%%'),
                    'Defects %': st.column_config.NumberColumn(format='%.2f%%'),
                    'Recent defects %': st.column_config.NumberColumn(format='%.2f%%'),
                    'Category share %': st.column_config.NumberColumn(format='%.1f%%'),
                },
            )
            fig = px.bar(df.sort_values('Score'), x='Score', y='Supplier', orientation='h', text='Score', range_x=[0, 100])
            fig.update_layout(xaxis_title='Supplier performance score', yaxis_title='')
            st.plotly_chart(fig, use_container_width=True)
            st.caption('The ranking is deterministic and transparent. Use Decision Copilot to add policy/contract interpretation for a specific business question.')
    else:
        st.info('Select at least two suppliers.')

else:
    st.subheader('Architecture & evaluation')
    st.markdown('''
**Design principle:** calculations and retrieval are separated from generation.

```text
Purchase-order data ──> Pandas analytics ──────────────┐
                                                      │
Policies & contracts ─> chunking ─> embeddings ─> Chroma ─┐
                                                          ├─> grounded prompt ─> Mistral ─> decision memo
User question ─────────> query embedding ────────────────┘
```

**Why this matters**
- Supplier KPIs are deterministic and auditable.
- RAG gives the model company-specific evidence without retraining it.
- Retrieved excerpts are visible to the user.
- A composite supplier score is transparent and decomposable.
- The system remains useful in fallback mode when the LLM is unavailable.
''')
    st.markdown('### Evaluation strategy')
    st.write('1. Unit-test deterministic calculations and chunking.')
    st.write('2. Evaluate retrieval with a small gold set and report Top-1 / Top-3 / Top-5 hit rate.')
    st.write('3. Review generated answers for groundedness, citation correctness and decision usefulness.')
    st.write('4. For production, add user acceptance metrics and business outcomes such as reduced analysis time or fewer supplier exceptions.')
    st.code('python scripts/evaluate_retrieval.py', language='bash')
    st.markdown('### Production hardening still required')
    st.write('Authentication, RBAC, document permissions, audit logging, secrets management, observability, PII/confidential-data controls, rate limits, CI/CD, backups, and a larger evaluation set.')
