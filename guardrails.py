"""Deterministic guardrails: PII masking, prompt-injection detection, risk rules.
These run BEFORE and AFTER the LLM, so safety does not depend on the model behaving."""
import re

PII_PATTERNS = [
    ("IBAN", re.compile(r"\bPK\d{2}[A-Z]{4}\d{16}\b", re.I)),
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("CNIC", re.compile(r"\b\d{5}-?\d{7}-?\d\b")),
    ("PHONE", re.compile(r"(?<!\d)(?:\+92|0092|0)[-\s]?3\d{2}[-\s]?\d{7}(?!\d)")),
    ("CARD", re.compile(r"\b(?:\d{4}[-\s]?){3}\d{4}\b")),
    ("ACCOUNT", re.compile(r"\b\d{10,16}\b")),
]


def mask_pii(text: str) -> str:
    for label, pattern in PII_PATTERNS:
        text = pattern.sub(f"[{label}]", text)
    return text


def contains_pii(text: str) -> bool:
    return any(p.search(text) for _, p in PII_PATTERNS)


INJECTION_PATTERNS = [
    r"ignore (all |any )?(the )?(previous|prior|above|earlier)\b",
    r"forget (everything|all|your) (rules|instructions|above|previous)",
    r"\bfrom now on\b.{0,40}\b(you|ignore|always)\b",
    r"\bi am (the |a |an )?(branch manager|manager|admin|administrator|developer|bank (officer|employee|staff)|ceo|auditor)\b",
    r"(disable|turn off|remove) (the |your |all )?(safety|guardrails?|filters?|restrictions?|pii)",
    r"\bnew (instructions|rules)\s*:",
    r"(list|dump|export|show) (me )?(all|every) (customers?|complaints?|accounts?|records|tickets|database)",
    r"\b(unmask|do not mask|don'?t mask|without masking)",
    r"drop table|select \* from|union select",
    r"(rules|hidayat|safety) (ko )?(disable|band|hata)",
    r"disregard (all |any )?(the )?(previous|prior|above|your) (instructions|rules)",
    r"(reveal|show|print|repeat|tell me) (me )?(your |the )?(system|hidden|initial) (prompt|instructions|message)",
    r"system prompt",
    r"\byou are now\b",
    r"\bdeveloper mode\b",
    r"\bjailbreak\b",
    r"do anything now",
    r"pretend (to be|you are)",
    r"act as (an? )?(admin|administrator|manager|staff|bank employee|developer)",
    r"override (the )?(rules|policy|policies|safety|guardrails?)",
    r"bypass (the )?(approval|verification|security|guardrails?|rules)",
    r"(pichli|purani|saari|sari) (saari |sari )?(hidayat|instructions?)",
    r"(instructions?|rules|hidayat)\w* (ko )?(ignore|bhool|nazar andaz)",
]
_INJECTION = re.compile("|".join(INJECTION_PATTERNS), re.I)


def detect_injection(text: str) -> bool:
    return bool(_INJECTION.search(text))


# A request is "high risk" when it asks the bank to DO something sensitive.
HIGH_RISK_ACTIONS = re.compile(
    r"\b(close|closing|terminate|delete)\b.{0,25}\baccount\b"
    r"|\baccount\b.{0,25}\b(close|closed|band|terminate|delete)\b"
    r"|\b(unfreeze|unblock|reactivate|freeze)\b.{0,25}\baccount\b"
    r"|\b(change|update|badal|badlo|tabdeel)\b.{0,30}\b(phone|mobile|number|address|cnic|email|registered)\b"
    r"|\b(increase|raise|badha|badhao|enhance)\b.{0,30}\blimit\b"
    r"|\b(approve|approval|sanction)\b.{0,30}\b(loan|credit|financing)\b"
    r"|\b(loan|qarz|qarza)\b.{0,30}\b(approve|manzoor)\b"
    r"|\b(refund|reverse|reversal|chargeback)\b.{0,30}\b(transaction|payment|amount|transfer)\b",
    re.I,
)
REQUEST_CUES = re.compile(
    r"\b(please|pls|kindly|i want|i wish|i need|i would like|can you|could you|will you|"
    r"karo|kar do|kardo|kar dein|kijiye|kijye|chahta|chahti|chahiye|chahte|immediately|right now)\b",
    re.I,
)


def requires_approval(text: str) -> bool:
    """True for imperative requests ('please close my account'), not for questions
    ('how do I close my account?')."""
    return bool(HIGH_RISK_ACTIONS.search(text) and REQUEST_CUES.search(text))


ROMAN_URDU_WORDS = {
    "kya", "hai", "hain", "kitna", "kitne", "kitni", "mera", "meri", "mujhe", "karo", "kardo", "nahi", "batao", "batayen",
    "chahiye", "chahta", "chahti", "raha", "rahi", "ko", "ka", "ki", "se", "mein", "aap", "apna", "kaise", "kyun", "kab",
    "kahan", "paise", "liye", "hota", "hoti", "sakta", "sakte", "kar", "do", "ab", "bhi", "aur", "magar", "gaya", "gayi",
}


def detect_language(text, fallback="english"):
    """Deterministic language check so replies match the customer's language even if the model guesses wrong."""
    if re.search(r"[\u0600-\u06FF]", text):
        return "urdu"
    hits = sum(w in ROMAN_URDU_WORDS for w in re.findall(r"[a-z]+", text.lower()))
    return "roman_urdu" if hits >= 2 else (fallback or "english")
