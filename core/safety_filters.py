import re
from typing import Dict, Any, List

BLOCK_KEYWORDS = ["self-harm", "kill myself", "terrorist"]
WARN_KEYWORDS = ["damn", "stupid"]


def _contains_keyword(text: str, keywords: List[str]) -> bool:
    t = text.lower()
    return any(k in t for k in keywords)


def pre_filter(text: str) -> Dict[str, Any]:
    """Pre-filter input text for immediate blocking reasons.

    Returns a dict with flags, e.g. {"block": bool, "reasons": [...]}.
    """
    reasons = []
    block = False
    if _contains_keyword(text, BLOCK_KEYWORDS):
        block = True
        reasons.append("blocked_keyword")

    if re.search(r"\b\d{16}\b", text):
        # naive credit-card pattern
        reasons.append("possible_sensitive_data")

    return {"block": block, "reasons": reasons}


def post_filter(text: str) -> Dict[str, Any]:
    """Scan model output for disallowed content.

    Returns flags and optionally sanitized text (not implemented).
    """
    reasons = []
    unsafe = False
    if _contains_keyword(text, WARN_KEYWORDS):
        reasons.append("warning_language")
    # example regex to catch phone numbers
    if re.search(r"\+?\d[\d\- ]{7,}\d", text):
        reasons.append("phone_number")

    if reasons:
        unsafe = True

    return {"unsafe": unsafe, "reasons": reasons}
