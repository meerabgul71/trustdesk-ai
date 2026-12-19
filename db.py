"""SQLite storage: complaints (seeded, synthetic), tickets, approval queue, audit log (+ observability fields)."""
import datetime as dt
import sqlite3

import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS complaints(id TEXT PRIMARY KEY, category TEXT, status TEXT, note TEXT, updated TEXT);
CREATE TABLE IF NOT EXISTS tickets(id INTEGER PRIMARY KEY AUTOINCREMENT, created TEXT, session TEXT, kind TEXT, summary TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS approvals(id INTEGER PRIMARY KEY AUTOINCREMENT, created TEXT, session TEXT, action_type TEXT,
    request_masked TEXT, status TEXT, decided_at TEXT, decided_by TEXT);
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, session TEXT, user_masked TEXT, intent TEXT,
    risk TEXT, tool TEXT, decision TEXT, sources TEXT, response_masked TEXT, trace TEXT);
"""
EXTRA_COLUMNS = {  # added by migration so older local databases keep working
    "audit": {"latency_ms": "INTEGER", "tokens_in": "INTEGER", "tokens_out": "INTEGER", "urgency": "TEXT", "steps_json": "TEXT"},
    "approvals": {"urgency": "TEXT", "summary": "TEXT"},
    "tickets": {"urgency": "TEXT"},
}
SEED = [
    ("CMP-1001", "ATM cash not dispensed", "In progress", "Investigating with ATM operator; update expected within 3 working days", "2026-12-15"),
    ("CMP-1002", "Duplicate card charge", "Resolved", "Duplicate amount refunded to the customer's account", "2026-12-10"),
    ("CMP-1003", "Mobile app login issue", "Open", "Assigned to the digital support team", "2026-12-16"),
    ("CMP-1004", "Failed transfer, amount deducted", "In progress", "Awaiting confirmation from the beneficiary bank", "2026-12-14"),
    ("CMP-1005", "Cheque book not received", "Resolved", "Re-dispatched and delivered", "2026-12-08"),
    ("CMP-1006", "Incorrect monthly fee", "Under review", "Fee charge audit in progress", "2026-12-12"),
]


def _conn():
    config.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(config.DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row
    return c


def _now():
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _run(sql, params=(), fetch=False):
    c = _conn()
    try:
        cur = c.execute(sql, params)
        rows = [dict(r) for r in cur.fetchall()] if fetch else cur.lastrowid
        c.commit()
        return rows
    finally:
        c.close()


def init():
    c = _conn()
    try:
        c.executescript(SCHEMA)
        for table, cols in EXTRA_COLUMNS.items():
            have = {r[1] for r in c.execute(f"PRAGMA table_info({table})")}
            for name, typ in cols.items():
                if name not in have:
                    c.execute(f"ALTER TABLE {table} ADD COLUMN {name} {typ}")
        if c.execute("SELECT COUNT(*) FROM complaints").fetchone()[0] == 0:
            c.executemany("INSERT INTO complaints VALUES (?,?,?,?,?)", SEED)
        c.commit()
    finally:
        c.close()


def get_complaint(cid):
    rows = _run("SELECT * FROM complaints WHERE id=?", (cid,), fetch=True)
    return rows[0] if rows else None


def create_ticket(session, summary, kind="ticket", urgency="low"):
    n = _run("INSERT INTO tickets(created,session,kind,summary,status,urgency) VALUES (?,?,?,?,'open',?)", (_now(), session, kind, summary, urgency))
    return f"TCK-{n:04d}"


def create_approval(session, action_type, request_masked, urgency="low", summary=""):
    return _run("INSERT INTO approvals(created,session,action_type,request_masked,status,urgency,summary) VALUES (?,?,?,?,'pending',?,?)",
                (_now(), session, action_type, request_masked, urgency, summary))


def list_approvals(status=None):
    if status:
        return _run("SELECT * FROM approvals WHERE status=? ORDER BY id DESC", (status,), fetch=True)
    return _run("SELECT * FROM approvals ORDER BY id DESC", fetch=True)


def decide_approval(approval_id, status, by="bank_officer"):
    _run("UPDATE approvals SET status=?, decided_at=?, decided_by=? WHERE id=?", (status, _now(), by, approval_id))


def log_audit(**k):
    _run("INSERT INTO audit(ts,session,user_masked,intent,risk,tool,decision,sources,response_masked,trace,latency_ms,tokens_in,tokens_out,urgency,steps_json)"
         " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
         (_now(), k["session"], k["user_masked"], k["intent"], k["risk"], k["tool"], k["decision"], k["sources"], k["response_masked"], k["trace"],
          k.get("latency_ms"), k.get("tokens_in"), k.get("tokens_out"), k.get("urgency"), k.get("steps_json")))


def list_audit(limit=500):
    return _run("SELECT * FROM audit ORDER BY id DESC LIMIT ?", (limit,), fetch=True)


def list_tickets():
    return _run("SELECT * FROM tickets ORDER BY id DESC", fetch=True)


def reset_demo():
    """Clear demo activity (audit, approvals, tickets) so a recording starts from a clean dashboard. Complaints are kept."""
    for table in ("audit", "approvals", "tickets"):
        _run(f"DELETE FROM {table}")
