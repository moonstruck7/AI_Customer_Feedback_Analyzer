"""Day 8 - edge-case signals around the sentiment score.

sarcasm_cue(text)             -> bool   text contains a common sarcasm pattern (low recall, heuristic)
rating_mismatch(label, rating)-> bool   star rating contradicts the predicted label
is_request(text)              -> bool   plain support request with no complaint wording

These are SIGNALS. They never change a label by themselves:
- sarcasm_cue and rating_mismatch can route an item to the LLM fallback (Cascade(edge_routing=True)).
- is_request lets the dashboard/alert engine treat "please cancel my order" differently from a complaint.
Nothing here has been validated on a fresh test set yet; measure with scripts/edge_case_check.py first.
"""
import math
import re

_SARCASM = [
    r"\byeah,?\s+right\b", r"\boh,?\s+sure\b", r"\bthanks for nothing\b", r"\bgreat,?\s+another\b",
    r"\bjust\s+(great|what i needed)\b", r"\boh,?\s+(great|wonderful|fantastic|lovely)\b",
    r"\breal genius\b", r"[\"'](great|amazing|excellent|wonderful|fantastic|perfect)[\"']", r"\s/s\b", "\U0001F644",
]
# Day 8 review of 25 flagged real reviews: "love how", "as if", "so much for" and "wow, just" mostly matched
# sincere text, so they were removed. Precision is still unmeasured; treat as a weak hint only.
_SARCASM_RE = re.compile("|".join(_SARCASM), re.IGNORECASE)

_REQUEST_ACTION = re.compile(
    r"\b(cancel|edit|modify|change|update|swap|switch|remove|delete|add|replace|correct|track|return)\w*\b",
    re.IGNORECASE)
_REQUEST_FRAME = re.compile(
    r"\b(how (do|can|to)|can you|could you|can ya|would it be possible|i want|i need|i would like|i'd like|"
    r"i have (got )?to|help|assist\w*|want to know|information|where to|what do i)\b", re.IGNORECASE)
_COMPLAINT = re.compile(
    r"\b(worst|terrible|awful|horrible|scam|fraud|cheat\w*|unacceptable|useless|waste|angry|disappointed|"
    r"rude|pathetic|disgusting|never|refund|complain\w*|ridiculous)\b|\U0001F621|\U0001F92C", re.IGNORECASE)


def sarcasm_cue(text) -> bool:
    return isinstance(text, str) and bool(_SARCASM_RE.search(text))


def rating_mismatch(label, rating) -> bool:
    """Star rating (1-5) contradicts the label: positive with 1-2 stars, or negative with 4-5 stars."""
    try:
        r = float(rating)
    except (TypeError, ValueError):
        return False
    if math.isnan(r):
        return False
    return (label == "positive" and r <= 2) or (label == "negative" and r >= 4)


def is_request(text) -> bool:
    if not isinstance(text, str) or not text.strip() or len(text.split()) > 30:
        return False
    if _COMPLAINT.search(text):
        return False
    return bool(_REQUEST_ACTION.search(text) or _REQUEST_FRAME.search(text))
