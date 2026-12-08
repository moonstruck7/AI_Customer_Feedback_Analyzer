"""Text cleaning: HTML/URL removal, normalization, and hash deduplication."""

import hashlib
import html
import re


def clean_text(text: str) -> str:
    """Strip HTML tags/entities, remove URLs, and normalize whitespace."""
    unescaped = html.unescape(text)
    no_html = re.sub(r"<[^>]+>", " ", unescaped)
    no_urls = re.sub(r"https?://\S+|www\.\S+", " ", no_html)
    return re.sub(r"\s+", " ", no_urls).strip()


def content_hash(text: str) -> str:
    """Return a SHA-256 hex digest for deduplication of normalized text."""
    normalized = clean_text(text).lower()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()
