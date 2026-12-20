"""Day 3 - PII masking.

mask_pii(text, use_ner=False) -> (masked_text, counts)
    counts example: {"EMAIL": 1, "PHONE": 2}

Masks: emails, UPI ids, payment cards (Luhn-checked), Aadhaar-style 12-digit ids,
PAN numbers, phone numbers (Indian mobiles and common separated formats), and
names introduced by a title ("Mr. Sharma", "Dr Rao") or "my name is X".

Limits (state these in the report): arbitrary names without a title are NOT caught by
the regex rules. Set use_ner=True to also mask PERSON entities with spaCy
(pip install spacy && python -m spacy download en_core_web_sm); it is optional and
may over-mask brand names.
Run AFTER cleaning (URLs are already removed there).
"""
import re
from collections import Counter

_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+")
_UPI = re.compile(
    r"(?<![\w.])[\w.\-]{2,}@(?:ok(?:icici|hdfcbank|axis|sbi)|ybl|paytm|upi|axl|ibl|apl|sbi|icici|hdfcbank)\b",
    re.IGNORECASE,
)
_CARD = re.compile(r"(?<![\d])(?:\d[ \-]?){12,18}\d(?![\d])")
_AADHAAR = re.compile(r"(?<!\d)(?<!\d[ \-])\d{4}[ \-]\d{4}[ \-]\d{4}(?![ \-]?\d)")
_PAN = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")
_PHONE_IN = re.compile(r"(?<!\d)(?:(?:\+|00)?91[\s\-]?)?0?[6-9]\d{4}[\s\-]?\d{5}(?!\d)")
_PHONE_GEN = re.compile(
    r"(?<![\w])(?<!\d[\s.\-])(?:\+\d{1,3}[\s.\-]?)?(?:\(\d{2,4}\)[\s.\-]?|\d{2,4}[\s.\-])\d{3,4}[\s.\-]\d{3,4}(?![\s.\-]?\d)"
)
_NAME_TITLE = re.compile(
    r"\b(?:Mr|Mrs|Ms|Miss|Mister|Dr|Prof|Shri|Smt)\.?\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?"
)
_NAME_INTRO = re.compile(r"(?i:\bmy name is\s+)[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?")


def _luhn_ok(digits: str) -> bool:
    total, alt = 0, False
    for ch in reversed(digits):
        d = int(ch)
        if alt:
            d *= 2
            if d > 9:
                d -= 9
        total += d
        alt = not alt
    return total % 10 == 0


def _sub(pattern, token, text, counts, key, validator=None):
    def repl(m):
        if validator and not validator(m.group(0)):
            return m.group(0)
        counts[key] += 1
        return token
    return pattern.sub(repl, text)


def _ner_names(text, counts):
    try:
        import spacy
        nlp = _ner_names.nlp
    except AttributeError:
        try:
            import spacy
            _ner_names.nlp = nlp = spacy.load("en_core_web_sm", disable=["parser", "lemmatizer"])
        except Exception:
            _ner_names.nlp = None
            return text
    except Exception:
        return text
    if nlp is None:
        return text
    doc = nlp(text)
    for ent in reversed(doc.ents):
        if ent.label_ == "PERSON":
            counts["NAME"] += 1
            text = text[: ent.start_char] + "[NAME]" + text[ent.end_char:]
    return text


def mask_pii(text, use_ner=False):
    counts = Counter()
    if not isinstance(text, str) or not text:
        return "", {}
    t = text
    t = _sub(_EMAIL, "[EMAIL]", t, counts, "EMAIL")
    t = _sub(_UPI, "[UPI]", t, counts, "UPI")
    t = _sub(_CARD, "[CARD]", t, counts, "CARD",
             validator=lambda s: 13 <= len(re.sub(r"\D", "", s)) <= 19 and _luhn_ok(re.sub(r"\D", "", s)))
    t = _sub(_AADHAAR, "[ID]", t, counts, "ID")
    t = _sub(_PAN, "[ID]", t, counts, "ID")
    t = _sub(_PHONE_IN, "[PHONE]", t, counts, "PHONE")
    t = _sub(_PHONE_GEN, "[PHONE]", t, counts, "PHONE")
    t = _sub(_NAME_TITLE, "[NAME]", t, counts, "NAME")
    t = _sub(_NAME_INTRO, "my name is [NAME]", t, counts, "NAME")
    if use_ner:
        t = _ner_names(t, counts)
    return t, dict(counts)


def mask(text, use_ner=False) -> str:
    return mask_pii(text, use_ner)[0]
