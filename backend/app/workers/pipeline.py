"""NLP processing pipeline orchestrator.

Calls nlp/ modules in order:
1. preprocess (cleaning, language, pii)
2. sentiment (model, cascade)
3. themes (embeddings, clustering, assign)
4. alerts (urgency, anomaly, notify)
"""


def run_pipeline(items: list[dict]) -> list[dict]:
    """Run the end-to-end NLP pipeline on a batch of feedback items."""
    raise NotImplementedError("Pipeline execution not implemented yet.")
