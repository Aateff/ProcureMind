---
title: AI Decision-Support Governance Note
document_type: governance
scope: global
---
# AI Decision-Support Governance Note

Generative AI may be used to summarise evidence and explain procurement analytics, but numerical KPIs and supplier rankings should be calculated deterministically from approved data sources. The model must not invent contract terms, supplier events, prices, or performance measures.

Retrieval-augmented generation should expose the evidence used for a recommendation. Users should be able to inspect the retrieved policy, contract, or procedure excerpt rather than trusting the generated narrative alone.

A high vector-similarity score indicates retrieval relevance, not factual certainty. It must not be presented as a calibrated probability that an answer is correct.

For material procurement decisions, the system is advisory. A human procurement owner remains responsible for approval. Production deployment should include authentication, role-based access, audit logging, document permissions, monitoring, secrets management, and controls for confidential information.
