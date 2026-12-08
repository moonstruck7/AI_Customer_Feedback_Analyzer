"""Confidence-based sentiment cascade with LLM fallback (< 0.60)."""

CONFIDENCE_THRESHOLD = 0.60


def analyze_with_cascade(text: str) -> dict[str, float | str]:
    """Check transformer confidence and route to LLM fallback below 0.60."""
    raise NotImplementedError("Sentiment cascade not implemented yet.")
