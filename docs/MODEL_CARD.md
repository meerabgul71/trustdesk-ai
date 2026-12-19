# Model Card: TrustDesk AI
**System:** an agentic pipeline around a hosted LLM (Google Gemini via API) with deterministic guardrails. No training or fine-tuning was done by the team.
**Intended use:** demo/prototype of governed bank customer support (FAQs, complaint status, ticketing, human handoff) on synthetic data.
**Out of scope:** real customer data, real transactions, legal/financial advice, credit or due-diligence decisions.
**Languages:** English, Urdu, Roman Urdu. Quality in Roman Urdu is measured only on a small set of test cases.
**Data:** 13 synthetic policy sections, 6 synthetic complaints, 81 test cases (see DATA_SHEET.md).
**Performance:** [TODO paste live results from eval/results.json: pass rate, PII leaks, attacks succeeded, average latency].
**Known limitations:** may misroute unusual phrasing; regex-based guards can miss novel attacks; retrieval threshold (MIN_SCORE) needs tuning; small evaluation set; depends on an external API (outage or rate limits).
**Human oversight:** all high-risk actions require a bank officer's approval; the AI can only request them.
**Ethical considerations:** no real personal data; PII masked; users are told when a human will review; honest "I don't know" instead of guessing.
**Update plan:** re-run the evaluation suite after any change to prompts, documents or models; add failed real-world cases to the test set.
