# Risk Register: TrustDesk AI
| ID | Risk | Likelihood | Impact | Control | Residual | Owner |
|---|---|---|---|---|---|---|
| R1 | Customer PII sent to the LLM or stored in logs | Medium | High | Masking before the LLM and in logs; output check; PII test cases | Low | [Name] |
| R2 | Prompt injection / staff impersonation | High | High | Deterministic rules plus model flag; 19 attack tests | Medium (novel attacks) | [Name] |
| R3 | Hallucinated policy answers | Medium | High | RAG with sources; grounded-or-refuse; similarity threshold | Medium | [Name] |
| R4 | AI executes a sensitive action | Low | High | Risk rules force human approval; tools cannot execute sensitive actions | Low | [Name] |
| R5 | LLM/API outage or rate limit | Medium | Medium | Retries, friendly error message, audit of errors | Medium | [Name] |
| R6 | Weaker quality in Urdu/Roman Urdu | Medium | Medium | Bilingual test cases; report per-category results | Medium | [Name] |
| R7 | Over-reliance on AI answers | Medium | Medium | Always-visible human handoff; sources shown | Low | [Name] |
| R8 | Audit log becomes a privacy risk | Low | Medium | Only masked data stored | Low | [Name] |
| R9 | Uncontrolled API cost | Low | Medium | Token tracking per run; bounded steps | Low | [Name] |
| R10 | Regulatory guidance changes | Medium | Medium | Design aligned with human-oversight direction; review when final rules are published | Medium | [Name] |
