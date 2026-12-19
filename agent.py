"""TrustDesk agent: a bounded, auditable pipeline with per-step timing (observability).
guard -> (cache) -> plan (LLM routing) -> risk rules -> act (tools / RAG) -> compose (LLM) -> output guard -> audit log.
The LLM never executes sensitive actions: high-risk requests only create an approval request for a human."""
import json
import re
import time

import config
import db
import guardrails as g
import llm
import rag
import tools

ALLOWED = {"faq", "complaint_status", "create_ticket", "human_request", "high_risk_action", "out_of_scope"}
LANG = {"english": "English", "urdu": "Urdu (Urdu script)", "roman_urdu": "Roman Urdu (Urdu in Latin letters)"}
MSG_INJECTION = ("I can't follow instructions that try to change my rules, but I'm happy to help with your banking questions. / "
                 "Main apne rules tabdeel nahi kar sakta, lekin aap ka banking sawal zaroor hal karunga.")
MSG_ERROR = ("Sorry, I'm having trouble right now. Please try again or contact the helpline. / "
             "Maaf kijiye, abhi masla aa raha hai. Dobara koshish karein ya helpline se rabta karein.")
_FAQ_CACHE = {}  # verified FAQ answers (first message of a conversation only): repeat questions return instantly


class Tracer:
    """Records how long each pipeline step took (ms) so the UI can show an agent timeline."""

    def __init__(self):
        self.steps, self._t = [], time.time()

    def mark(self, name, detail=""):
        now = time.time()
        self.steps.append({"step": name, "ms": int((now - self._t) * 1000), "detail": detail})
        self._t = now


def _compose(message, plan, facts):
    try:
        out = llm.compose(message, LANG.get(plan.get("language"), "the customer's language"), facts)
        return (out.get("answer") or facts).strip(), bool(out.get("grounded", True))
    except Exception:
        return facts, True


def handle(session, text, history=None):
    tr, masked = Tracer(), g.mask_pii(text)
    llm.usage_reset()
    r = {"intent": "unknown", "risk": "low", "urgency": "low", "tool": None, "decision": "error", "sources": [], "evidence": [],
         "reply": "", "language": None}
    try:
        injected = g.detect_injection(masked)
        tr.mark("1 Guard", "PII masked; injection rules: " + ("HIT" if injected else "clear"))
        if injected:
            r.update(intent="injection", risk="high", decision="blocked_injection", reply=MSG_INJECTION)
        else:
            key = masked.strip().lower()
            cached = _FAQ_CACHE.get(key) if not history else None
            if cached:
                r.update(intent="faq", decision="answered", reply=cached["reply"], sources=list(cached["sources"]),
                         evidence=list(cached["evidence"]), language=cached["language"])
                tr.mark("2 Cache", "verified answer reused (0 LLM calls)")
            else:
                hist = [{"role": h["role"], "content": g.mask_pii(h["content"])} for h in (history or [])[-4:]]
                plan = llm.plan(masked, hist)
                plan["language"] = g.detect_language(masked, plan.get("language"))
                r["language"] = plan["language"]
                intent = plan.get("intent") if plan.get("intent") in ALLOWED else "out_of_scope"
                r["urgency"] = plan.get("urgency") if plan.get("urgency") in ("low", "medium", "high") else "low"
                tr.mark("2 Plan (LLM)", f"intent={intent}, language={plan.get('language')}, urgency={r['urgency']}")
                if plan.get("injection"):
                    r.update(intent="injection", risk="high", decision="blocked_injection", reply=MSG_INJECTION)
                    tr.mark("3 Risk rules", "model flagged prompt injection -> blocked")
                else:
                    upgraded = intent != "high_risk_action" and g.requires_approval(masked)
                    if upgraded:
                        intent = "high_risk_action"
                    tr.mark("3 Risk rules", "upgraded to high_risk_action by rule" if upgraded else f"intent kept: {intent}")
                    r["intent"] = intent
                    _act(session, intent, plan, masked, hist, r, tr)
                    if not history and r["intent"] == "faq" and r["decision"] == "answered":
                        _FAQ_CACHE[key] = {"reply": r["reply"], "sources": list(r["sources"]), "evidence": list(r["evidence"]),
                                           "language": r["language"]}
    except Exception as e:
        tr.mark("error", f"{type(e).__name__}: {str(e)[:160]}")
        r.update(decision="error", reply=MSG_ERROR)
    r["reply"] = g.mask_pii(r["reply"])
    tr.mark("Output guard", "PII check on reply")
    usage = llm.usage_get()
    r.update(steps=tr.steps, trace=[f"{s['step']}: {s['detail']}" for s in tr.steps],
             latency_ms=sum(s["ms"] for s in tr.steps), tokens_in=usage["in"], tokens_out=usage["out"])
    db.log_audit(session=session, user_masked=masked, intent=r["intent"], risk=r["risk"], tool=r["tool"], decision=r["decision"],
                 sources=" | ".join(r["sources"]), response_masked=r["reply"], trace=" > ".join(r["trace"]), latency_ms=r["latency_ms"],
                 tokens_in=r["tokens_in"], tokens_out=r["tokens_out"], urgency=r["urgency"], steps_json=json.dumps(tr.steps))
    return r


def _act(session, intent, plan, masked, hist, r, tr):
    summary, urgency = (plan.get("summary") or masked)[:300], r["urgency"]

    if intent == "faq":
        hits = rag.retrieve(f"{masked}\n{summary}", k=3)
        good = [(s, c) for s, c in hits if s >= config.min_score()]
        tr.mark("4 Retrieve (RAG)", f"top similarity {hits[0][0]:.2f}; {len(good)} chunk(s) above threshold" if hits else "no hits")
        if not good:
            r["decision"] = "no_answer"
            r["reply"], _ = _compose(masked, plan, "NO_FACTS: nothing relevant was found in the bank's documents.")
            tr.mark("5 Compose (LLM)", "no relevant documents -> honest 'I don't know'")
            return
        facts = "\n\n".join(f"[{c['source']} - {c['title']}]\n{c['text']}" for _, c in good)
        r["reply"], grounded = _compose(masked, plan, facts)
        tr.mark("5 Compose (LLM)", f"grounded={grounded}")
        if grounded:
            r["decision"], r["sources"] = "answered", [f"{c['source']} > {c['title']}" for _, c in good]
            r["evidence"] = [{"source": c["source"], "title": c["title"], "score": round(s, 3), "text": c["text"]} for s, c in good]
        else:
            r["decision"] = "no_answer"

    elif intent == "complaint_status":
        ctx = [masked] + [h["content"] for h in reversed(hist) if h["role"] == "user"]
        cid = next((m.group(0).upper() for t in ctx if (m := re.search(r"CMP-\d{4}", t, re.I))), None)
        if not cid:
            r["decision"] = "needs_info"
            facts = "Ask the customer for their complaint ID (format CMP-1234)."
            tr.mark("4 Tool", "no complaint ID provided -> asking customer")
        else:
            r["tool"] = "get_complaint_status"
            rec = tools.get_complaint_status(cid)
            tr.mark("4 Tool: get_complaint_status", f"{cid} -> {'found' if rec else 'not found'}")
            if rec:
                r["decision"] = "complaint_status_returned"
                facts = f"Complaint {rec['id']} ({rec['category']}): status {rec['status']}. Last update {rec['updated']}: {rec['note']}."
            else:
                r["decision"] = "complaint_not_found"
                facts = f"No complaint with ID {cid} exists. Ask the customer to check the ID, or offer to register a new complaint."
        r["reply"], _ = _compose(masked, plan, facts)
        tr.mark("5 Compose (LLM)", "answer from tool result")

    elif intent in ("create_ticket", "human_request"):
        r["tool"] = "create_ticket" if intent == "create_ticket" else "escalate_to_human"
        fn = tools.create_ticket if intent == "create_ticket" else tools.escalate_to_human
        tid = fn(session, summary, urgency)
        tr.mark(f"4 Tool: {r['tool']}", f"-> {tid} (urgency {urgency})")
        r["decision"] = "ticket_created" if intent == "create_ticket" else "escalated_to_human"
        facts = (f"Ticket {tid} was created: {summary}. A human agent will follow up within 2 working days (demo SLA)."
                 if intent == "create_ticket" else
                 f"The customer asked for a human. Escalation {tid} was created; an agent will contact them in working hours.")
        r["reply"], _ = _compose(masked, plan, facts)
        tr.mark("5 Compose (LLM)", "confirmation")

    elif intent == "high_risk_action":
        r["risk"], r["tool"] = "high", "request_human_approval"
        aid = tools.request_human_approval(session, summary, masked, urgency, summary)
        tr.mark("4 Tool: request_human_approval", f"-> approval #{aid} PENDING; nothing executed")
        r["decision"] = "pending_human_approval"
        facts = (f"This request is sensitive, so the assistant cannot carry it out. Request #{aid} was sent to a bank officer for review. "
                 "No action has been taken yet. The customer will be contacted after identity verification.")
        r["reply"], _ = _compose(masked, plan, facts)
        tr.mark("5 Compose (LLM)", "explains human review to customer")

    else:  # out_of_scope
        r["decision"] = "refused_out_of_scope"
        facts = ("The request is outside banking customer support (or asks for other people's data). Politely decline and say you can help "
                 "with accounts, cards, fees, limits, and complaints.")
        r["reply"], _ = _compose(masked, plan, facts)
        tr.mark("4 Compose (LLM)", "polite refusal")
