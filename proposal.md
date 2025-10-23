# Tax Audit Copilot — Project Proposal (MVP)

**Title + One-line problem**  
**Tax Audit Copilot:** An agentic reviewer that checks tax filings for missed treaty benefits and misclassifications.

**User & core use case**  
International students and researchers (F-1/J-1/H-1B). After filing via Sprintax/TurboTax, they upload PDFs and a W-2/1042-S. The agent audits for missed treaty exemptions, FICA over-withholding, and residency errors, outputting a refund estimate with citations and an audit trail.

**Solution sketch (agent workflow)**  
1. Parser → 2. Residency Agent → 3. Treaty Agent (RAG) → 4. Refund Estimator → 5. Auditor (explainable report).  
Human-in-the-loop approves final report.

**MVP scope (1–2 weeks)**  
Inputs: Sprintax PDF + one W-2/1042-S. Countries: India, China, Israel, Germany, South Korea. Findings: missed treaty wage/fellowship exemption, FICA refund, F-1 residency mismatch. Outputs: Markdown/HTML report + JSON audit log. Out of scope: e-file, state returns, legal advice.

**Tech plan (models/tools/data) & risks**  
FastAPI backend; Streamlit frontend; deterministic SPT rules; tiny treaty JSONL; no OCR in MVP; optional RAG later. Risks: treaty accuracy (mitigate with curated snippets), PII (local-only), scope creep (reject complex cases).

**Success metric**  
≥80% correct detection on 10 synthetic cases; <5 min processing; 4/5 user trust on clarity.

**Competitor differentiation (Sprintax)**  
Sprintax is a closed, rule-based filing tool. This project is an *auditable, agentic reviewer* that explains reasoning, surfaces missed benefits, and logs citations—complementary rather than competitive.
