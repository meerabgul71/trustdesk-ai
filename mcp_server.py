"""MCP server exposing TrustDesk's tools to any MCP client (least privilege).
Only read-only and low-risk tools are exposed. Sensitive actions can only be REQUESTED for human approval.
Run:  python mcp_server.py   (stdio transport).  Requires: pip install "mcp<2" (v1 API)"""
from mcp.server.fastmcp import FastMCP

import db
import guardrails as g
import tools

db.init()
mcp = FastMCP("trustdesk-tools")


@mcp.tool()
def get_complaint_status(complaint_id: str) -> dict:
    """Look up the status of a complaint by its ID (format CMP-1234). Read-only."""
    rec = tools.get_complaint_status(g.mask_pii(complaint_id).strip())
    return rec or {"error": "complaint not found"}


@mcp.tool()
def create_support_ticket(summary: str, urgency: str = "low") -> str:
    """Create a support ticket. Personal data in the summary is masked before storage."""
    return tools.create_ticket("mcp", g.mask_pii(summary), urgency if urgency in ("low", "medium", "high") else "low")


@mcp.tool()
def request_human_approval(action_type: str, request: str, urgency: str = "high") -> str:
    """Queue a sensitive request (close account, raise limit, loan, refund) for a bank officer. Never executes the action."""
    aid = tools.request_human_approval("mcp", g.mask_pii(action_type), g.mask_pii(request), urgency, g.mask_pii(action_type))
    return f"Approval request #{aid} created (pending human review). No action executed."


if __name__ == "__main__":
    mcp.run()
