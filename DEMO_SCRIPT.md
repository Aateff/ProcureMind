# 4-minute demonstration script

## 0:00–0:35 — problem

“ProcureMind explores how generative AI can complement traditional business analytics in procurement. Supplier decisions depend on structured data such as prices, delays and defects, but also on unstructured information such as contracts and procurement policies. I wanted one workflow that could use both.”

## 0:35–1:20 — Supplier 360

Open Atlas Components.

“The KPI layer is deterministic. Python calculates on-time delivery, defects, price variance, recent trend and concentration. I deliberately separate the latest 90 days from the historical average because historical performance can hide a recent deterioration.”

Point to recent OTD and defect rate.

## 1:20–2:45 — Decision Copilot

Use Atlas allocation question.

“The question goes to the FastAPI backend. I add the calculated supplier context, embed the question, retrieve relevant policy and contract passages from ChromaDB, and then give both the structured analytics and retrieved evidence to Mistral.”

After the answer appears, expand S1/S2.

“I expose the source passages so the recommendation is inspectable. This relevance number is vector similarity, not a probability that the answer is correct.”

## 2:45–3:30 — comparison

Use Nova vs Meridian.

“The second case shows why this isn't simply supplier ranking. Nova is cheaper, while Meridian is more reliable. The deterministic layer gives the metrics and score; the AI layer explains the trade-off against the business objective and relevant policy.”

## 3:30–4:00 — limitations

“This is a functional prototype rather than production software. Before production I would add authentication, role-based document access, audit logging, monitoring, confidential-data controls and a much larger evaluation set. I also evaluate retrieval separately using a small gold question set.”
