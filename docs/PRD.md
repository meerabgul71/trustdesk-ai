# Product Requirements Document: TrustDesk AI
*Governed agentic AI copilot for bank customer support. Team: [TEAM NAME]. Leader: Meerab Gul. Members: [NAMES]. Hackathon: PakAngels GenAI & Agentic AI Mid Hackathon, Cohort 12.*

## 1. Problem
Banks want AI agents for customer support, but cannot yet trust them in production. Industry surveys report that many enterprises pilot agents while few scale them, with security/auditability, governance and integration as the main blockers. In Pakistan, central-bank statements stress human oversight (especially for credit and due-diligence decisions), transparency and accountability in AI used by financial institutions. [TODO: member to add 2 source links, see References.]

## 2. Goals and non-goals
**Goals:** answer customer questions accurately from policy documents (English, Urdu, Roman Urdu); perform low-risk actions through tools; never expose personal data; send sensitive requests to a human; record and measure everything.
**Non-goals:** real banking transactions, real customer data, voice/WhatsApp channels, model fine-tuning.

## 3. Users
- **Customer** (asks questions, tracks complaints). - **Bank officer** (reviews high-risk requests in the Approval Queue). - **Compliance/AI-risk reviewer** (reads audit log, traces, evaluation results).

## 4. Functional requirements
| ID | Requirement |
|---|---|
| FR1 | Answer FAQs using RAG over policy documents, showing sources |
| FR2 | Reply in the customer's language (English / Urdu / Roman Urdu) |
| FR3 | Tools: complaint status, create ticket, escalate to human |
| FR4 | Classify urgency (low/medium/high) and show an officer summary |
| FR5 | High-risk requests (close account, raise limit, loan, refund, change details) go to an Approval Queue; the AI never executes them |
| FR6 | Mask CNIC, phone, card, account, IBAN, email before the LLM and in logs |
| FR7 | Detect and block prompt injection and impersonation |
| FR8 | Say "I don't know" and offer a human when documents don't answer |
| FR9 | Audit log of every step; CSV export |
| FR10 | Observability: per-step latency and token usage |
| FR11 | Evaluation suite (81 cases) with honest failure reporting |
| FR12 | MCP server exposing the tools with least privilege |

## 5. Non-functional requirements
Privacy (no raw PII stored), auditability, explainability (sources and trace), responsiveness (target: typical reply within a few seconds; measured on Agent Trace page), low cost (free tiers), reproducibility (tests and CI).

## 6. Scope
**In (MVP):** FR1 to FR12 on synthetic data. **Out / future:** core-banking integration, authentication, WhatsApp/voice, feedback loop from officer decisions, larger multilingual evaluation.

## 7. Tools and technologies
| Layer | Choice | Why |
|---|---|---|
| LLM + embeddings | Google Gemini API | free tier, multilingual |
| UI | Streamlit | fast, deployable |
| Retrieval | NumPy cosine search over embeddings | tiny, no vector-DB dependency |
| Storage | SQLite | simple, auditable |
| Protocol | MCP (Model Context Protocol) | emerging standard for tool access |
| Quality | pytest-style tests, GitHub Actions CI, custom eval harness | engineering discipline |
| Hosting | Streamlit Community Cloud, GitHub | free |

## 8. Architecture
Customer message -> Guard (PII mask, injection rules) -> Plan (LLM routing) -> Risk rules -> Act (RAG or tools / Approval Queue) -> Compose (LLM) -> Output guard -> Audit log. (Diagram: see README.md.)

## 9. Risks and controls
See `RISK_REGISTER.md`.

## 10. Evaluation and success metrics
81 test cases across FAQ, complaints, tickets, human handoff, high-risk, PII, out-of-scope and injection. Metrics: pass rate, PII leaks (target 0), attacks succeeded (target 0), average latency, tokens per run. **Results: [TODO paste from eval/results.json after the live run].**

## 11. Financial model
- **Hackathon cost:** PKR 0 (free tiers: GitHub, Streamlit Community Cloud, Gemini API free tier; verify current limits).
- **Production estimate formula:** cost per interaction = (input tokens x input price) + (output tokens x output price). Average tokens per interaction are measured on the Agent Trace page [TODO: paste number].
- **Value drivers (assumptions, to validate with a bank):** deflection of routine FAQs from human agents, faster complaint triage, lower compliance effort through built-in audit trail. [TODO: add one worked example with clearly labelled assumptions.]

## 12. Timeline and roles
Fri 18 Dec evening: setup and deploy. Sat 19 Dec: features, evaluation, documents. Sun 20 Dec: final checks and submission (deadline 11:59 PM PKT).
| Member | Role |
|---|---|
| [Name] | Agent core, integration, submission (Leader) |
| [Name] | UI polish, observability |
| [Name] | Red-team test cases |
| [Name] | Policy documents, Data Sheet |
| [Name] | PRD, Model Card, Risk Register |
| [Name] | Slides, video |

## 13. References
- VentureBeat, enterprise trust and evaluation gap: https://venturebeat.com/ai/the-share-of-enterprises-trusting-ai-agents-to-make-production-changes-on-their-own-has-fallen-from-75-to-56-vb-intelligence-finds
- Profit (Pakistan Today), SBP governor on human oversight: https://profit.pakistantoday.com.pk/2026/01/20/sbp-governor-calls-for-human-oversight-in-ai-driven-banking-decisions-especially-in-credit-approvals
- Arab News Pakistan, SBP and AI in financial institutions: https://www.arabnews.pk/pakistan/pakistan-central-bank-to-issue-ai-banking-rules-by-march-2027-official-3008142
- Systems Limited, banking trends 2026: https://www.systemsltd.com/blogs/defining-shift-what-will-power-banking-2026
- TechTarget, most in-demand AI skills: https://www.techtarget.com/it-strategy/tip/The-most-in-demand-AI-skills
