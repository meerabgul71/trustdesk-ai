"""The agent's tools. Each is small, explicit and logged. Sensitive actions never execute here:
they only create an approval request for a human bank officer. (Also exposed via mcp_server.py.)"""
import db


def get_complaint_status(complaint_id: str):
    return db.get_complaint(complaint_id.upper())


def create_ticket(session: str, summary: str, urgency: str = "low") -> str:
    return db.create_ticket(session, summary, kind="ticket", urgency=urgency)


def escalate_to_human(session: str, summary: str, urgency: str = "low") -> str:
    return db.create_ticket(session, summary, kind="escalation", urgency=urgency)


def request_human_approval(session: str, action_type: str, request_masked: str, urgency: str = "low", summary: str = "") -> int:
    return db.create_approval(session, action_type, request_masked, urgency, summary)


TOOLS = {
    "get_complaint_status": "read-only lookup (low risk)",
    "create_ticket": "creates a support ticket (low risk)",
    "escalate_to_human": "hands the chat to a human agent (low risk)",
    "request_human_approval": "queues a sensitive request for a bank officer (high risk: never executed autonomously)",
}
