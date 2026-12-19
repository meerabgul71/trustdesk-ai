# Video script (target 5:00, max 6:00). Record on Zoom: share screen, speak over slides and live demo.
| Time | Scene | What to say / show | Who |
|---|---|---|---|
| 0:00 | Intro | "We are [team]. This is TrustDesk AI: a governed AI copilot for bank customer support." | Leader |
| 0:20 | Problem (30s) | Banks want AI agents but can't trust them: privacy, wrong answers, no audit, no human control. | Leader |
| 0:50 | Solution (45s) | Answers from policy documents with sources, in Urdu/Roman Urdu/English; tools for complaints; risky requests go to a human. | Leader |
| 1:35 | Tech stack (30s) | Gemini, RAG, Streamlit, SQLite, MCP server, GitHub Actions CI. | [Member] |
| 2:05 | Architecture (45s) | Show diagram: Guard -> Plan -> Risk rules -> Act -> Compose -> Output guard -> Audit log. | [Member] |
| 2:50 | Live demo (2 min) | In the **Control Room**: 1) Roman Urdu question, open the Evidence tab and show the highlighted source. 2) "Please close my account": the request appears in the officer console, click Approve. 3) PII message: show the masked audit stream. 4) Open **Attack Lab**, click Run all attacks, point at the layer that stopped each one. 5) Show Evaluation and Agent Trace. | Leader |
| 4:50 | Team (30s) | Each member says one sentence about their contribution (be truthful). | All |
| 5:20 | Close | "Thank you. Code and live app links are in our submission." | Leader |
**Tips:** rehearse once; keep the app open in two tabs; use the example buttons in the chat; speak Urdu or English (both allowed); the final link must be viewable by anyone.
