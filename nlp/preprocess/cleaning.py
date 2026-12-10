"""Day 2 - text cleaning, hashing and de-duplication.

Public API (agreed signatures, used by backend/app/workers/pipeline.py):
    clean_text(text) -> str
    text_hash(clean) -> str          # sha256 hex, used for de-dup
    clean_record(record) -> dict     # adds clean_text + text_hash
    dedupe(records) -> list          # keeps first record per text_hash

Design notes
- Case is kept (the sentiment transformer is cased; "WORST" carries signal).
- Emojis are kept (they carry sentiment).
- Emails/phones are NOT touched here; PII masking is a separate step (Day 3).
"""
import hashlib
import html
import re
import sys
from turtle import pd
import unicodedata

_LIT_ESC_U = re.compile(r"\\u([0-9a-fA-F]{4})")   # literal "\u00f1" in exported text
_LIT_WS = re.compile(r"\\[nrt]")                    # literal "\n", "\r", "\t"
_LIT_QUOTE = re.compile(r"\\([\"'])")               # literal \" and \'{
_TAG = re.compile(r"<[^>\n]{1,200}>")
_URL = re.compile(r"(?:https?://|www\.)\S+", re.IGNORECASE)
_PLACEHOLDER = re.compile(r"\{\{[^{}]{1,60}\}\}")   # e.g. {{Order Number}}
_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f\u200b-\u200d\ufeff]")
_LETTER_RUN = re.compile(r"([^\W\d_])\1{2,}")       # sooooo -> soo, goood -> good
_PUNCT_RUN = re.compile(r"([!?.,*\-])\1{3,}")       # !!!!!! -> !!!
_SPACES = re.compile(r"\s+")


def clean_text(text) -> str:
    """Return cleaned text, or "" for empty / non-string input."""
    if not isinstance(text, str):
        return ""
    t = _LIT_ESC_U.sub(lambda m: chr(int(m.group(1), 16)), text)
    t = _LIT_WS.sub(" ", t)
    t = _LIT_QUOTE.sub(r"\1", t)
    t = html.unescape(t)
    t = _TAG.sub(" ", t)
    t = _URL.sub(" ", t)
    t = _PLACEHOLDER.sub(" ", t)
    t = unicodedata.normalize("NFKC", t)
    t = _CONTROL.sub("", t)
    t = _LETTER_RUN.sub(r"\1\1", t)
    t = _PUNCT_RUN.sub(r"\1\1\1", t)
    return _SPACES.sub(" ", t).strip()


def text_hash(clean: str) -> str:
    """Stable de-dup key: casefolded, whitespace-collapsed sha256."""
    key = _SPACES.sub(" ", clean.casefold()).strip()
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def clean_record(record: dict, text_key: str = "text") -> dict:
    """Return a copy of record with clean_text and text_hash added."""
    out = dict(record)
    c = clean_text(record.get(text_key))
    out["clean_text"] = c
    out["text_hash"] = text_hash(c) if c else None
    return out


def dedupe(records):
    """Drop empty records and exact duplicates (by text_hash), keeping the first."""
    seen, kept = set(), []
    for r in records:
        h = r.get("text_hash")
        if not h or h in seen:
            continue
        seen.add(h)
        kept.append(r)
    return kept


def main():  # python -m nlp.preprocess.cleaning data/feedback_all.csv data/feedback_clean.csv
    import sys
    import pandas as pd
    src = sys.argv[1] if len(sys.argv) > 1 else "data/feedback_all.csv"
    dst = sys.argv[2] if len(sys.argv) > 2 else "data/feedback_clean.csv"
    df = pd.read_csv(src)
    df["clean_text"] = df["text"].map(clean_text)
    df["text_hash"] = df["clean_text"].map(lambda c: text_hash(c) if c else None)
    before = len(df)
    df = df[df["clean_text"] != ""].drop_duplicates(subset="text_hash")
    df.to_csv(dst, index=False)
    print(f"{before} -> {len(df)} rows after cleaning and de-dup")
    print(df["source"].value_counts())


if __name__ == "__main__":
    main()
