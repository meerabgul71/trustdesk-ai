# TrustDesk AI 🛡️
**Governed agentic AI copilot for bank customer support** (English / Urdu / Roman Urdu).
Built for the PakAngels GenAI & Agentic AI Mid Hackathon (Cohort 12). All data is synthetic.

## Why
Banks want AI agents, but trust is the blocker: agents need controlled autonomy, privacy protection,
human oversight and measurable reliability. TrustDesk shows these as working features, not slides.

## What's new in v3
- **Control Room:** customer chat, bank-officer console (approve/reject) and a live audit stream on one screen
- **Attack Lab:** 14 ready attacks plus your own; every attempt shows which defence layer stopped it
- **Evidence view:** answers show the exact policy text they are based on, with matching numbers highlighted; downloadable interaction reports
- **Impact & Cost:** editable cost model using this app's measured tokens per interaction
- **Speed and resilience:** model auto-discovery, timeouts, fast fallback, verified-answer cache
- **Urdu support:** right-to-left rendering and deterministic language detection (replies follow the customer's language)
- **Demo tools:** one-click reset so a recording starts from a clean dashboard

## What's new in v2
Redesigned UI, **Agent Trace** observability page (per-step latency, tokens), urgency triage with officer summaries, 81-case red-team suite, **MCP server** (`mcp_server.py`), GitHub Actions CI, and a `docs/` folder (PRD, Model Card, Risk Register, Data Sheet, video script, slides outline).

## Features
- **RAG with sources** over bank policy documents (Gemini embeddings, numpy cosine search)
- **Tool calling:** complaint status, ticket creation, human escalation
- **Risk-tiered autonomy:** sensitive requests (close account, raise limit, loan approval, refund) go to an **Approval Queue**; the AI never executes them
- **Guardrails:** PII masking (CNIC, phone, card, account, IBAN, email) before the LLM and in outputs; prompt-injection detection; "I don't know" when documents don't answer
- **Audit log** of every step (masked data only), downloadable as CSV
- **Evaluation harness:** 81 test cases (FAQ, tools, PII, out-of-scope, injection) with honest failure reporting

## Architecture
```mermaid
flowchart LR
  U[Customer message] --> G1[Guard: PII mask + injection rules]
  G1 --> P[LLM routing: intent, language]
  P --> R{Risk rules}
  R -- low --> A[RAG + tools]
  R -- high --> Q[Approval Queue -> human officer]
  A --> C[Grounded answer in customer's language]
  Q --> C
  C --> G2[Output PII check]
  G2 --> L[(Audit log)]
  G2 --> O[Reply]
```

## Run locally (Windows PowerShell)
```powershell
cd trustdesk-ai
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # then open .env and paste your GEMINI_API_KEY
streamlit run app.py
```
Free API key: https://aistudio.google.com/apikey

## MCP server (optional)
```powershell
pip install -r requirements-dev.txt
python mcp_server.py
```
Exposes `get_complaint_status`, `create_support_ticket` and `request_human_approval` (request only, never executes) to any MCP client.

## Deploy (Streamlit Community Cloud)
1. Push this folder to a public GitHub repo. 2. share.streamlit.io > New app > pick the repo, main file `app.py`.
3. App settings > Secrets: `GEMINI_API_KEY = "your_key"`.

## Evaluate
```powershell
python -m eval.run_eval --delay 4     # real model; takes a few minutes on free tier
```
Results are written to `eval/results.json` and shown on the app's **Evaluation** page.
Tune `MIN_SCORE` (default 0.55) if too many FAQs are refused or too many off-topic questions slip through.
If a model name is rejected, set `GEMINI_MODEL` (e.g. `gemini-flash-latest`).

## Project structure
`app.py` UI · `agent.py` pipeline · `guardrails.py` PII/injection/risk · `rag.py` retrieval · `llm.py` Gemini · `tools.py` tools · `db.py` SQLite · `eval/` tests · `data/policies/` synthetic bank documents

## Limitations
Synthetic data; approvals do not trigger real banking actions; rule-based guards can miss novel attacks; small test set; SQLite resets on Streamlit Cloud restarts. Aligned with the direction of regulator guidance on human oversight, not a compliance claim.
