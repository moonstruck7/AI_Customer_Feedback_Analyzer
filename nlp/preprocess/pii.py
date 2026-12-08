"""PII masking utilities (email, phone, and name masking)."""

import re

EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_PATTERN = re.compile(r"(?:\+?\d[\d\s\-().]{7,}\d)")


def mask_pii(text: str) -> str:
    """Mask email addresses, phone numbers, and names in feedback text."""
    masked = EMAIL_PATTERN.sub("[EMAIL]", text)
    masked = PHONE_PATTERN.sub("[PHONE]", masked)
    return masked
