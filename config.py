"""Central configuration. Secrets come from env vars, a .env file, or Streamlit secrets."""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
POLICY_DIR = DATA_DIR / "policies"
DB_PATH = Path(os.getenv("TRUSTDESK_DB") or DATA_DIR / "trustdesk.db")
INDEX_VEC = DATA_DIR / "index_vectors.npy"
INDEX_META = DATA_DIR / "index_meta.json"
EVAL_RESULTS = ROOT / "eval" / "results.json"
BANK_NAME = "Karachi Trust Bank (demo)"

# Mock mode is ONLY for offline tests of the pipeline. Never used in production.
MOCK = os.getenv("TRUSTDESK_MOCK") == "1"


def get_secret(name, default=""):
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st
        return str(st.secrets.get(name, default))
    except Exception:
        return default


def min_score():
    """Minimum cosine similarity for a document chunk to count as relevant."""
    if MOCK:
        return 0.10
    return float(get_secret("MIN_SCORE", "0.55") or 0.55)
