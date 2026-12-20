"""One call for the worker: raw texts in, DB-ready dicts out.

    from nlp.analyze import analyze_texts
    rows = analyze_texts(["Great app!", "bahut achcha hua"], model=shared_model, fallback=llm_or_None)

Each row:
    clean_text, text_hash, language, lang_conf, pii,
    label, score, confidence        final values (from the LLM if it was used, else local)
    source                          "local" | "llm"
    needs_fallback, fallback_reason, fallback_status     see nlp/sentiment/cascade.py
    local_label, local_confidence   what the local model said, for audit
    is_request, sarcasm_cue, rating_mismatch   Day 8 signals (see nlp/sentiment/edge_cases.py)

Create the SentimentModel (and Cascade) ONCE and reuse; loading per call is slow.
"""
from nlp.preprocess import preprocess
from nlp.sentiment import CONF_THRESHOLD, Cascade, SentimentModel  # noqa: F401  (CONF_THRESHOLD re-exported)
from nlp.sentiment.edge_cases import is_request, rating_mismatch, sarcasm_cue


def analyze_texts(raw_texts, model=None, fallback=None, cascade=None, batch_size=32,
                  ratings=None, edge_routing=False):
    """ratings: optional list of star ratings (1-5, None/NaN allowed) aligned with raw_texts.
    edge_routing=True also routes sarcasm cues and rating/label mismatches to the fallback (off by default)."""
    cascade = cascade or Cascade(model or SentimentModel(), fallback, edge_routing=edge_routing)
    pre = [preprocess(t) for t in raw_texts]
    res = cascade.run([p["clean_text"] for p in pre], [p["language"] for p in pre],
                      ratings=ratings, batch_size=batch_size)
    out = []
    for i, (p, r) in enumerate(zip(pre, res)):
        out.append({
            "clean_text": p["clean_text"], "text_hash": p["text_hash"],
            "language": p["language"], "lang_conf": p["lang_conf"], "pii": p["pii"],
            "label": r.label, "score": r.score, "confidence": r.confidence,
            "source": r.source,
            "needs_fallback": r.fallback_reason is not None,
            "fallback_reason": r.fallback_reason, "fallback_status": r.fallback_status,
            "local_label": r.local.label, "local_confidence": r.local.confidence,
            "is_request": is_request(p["clean_text"]),
            "sarcasm_cue": sarcasm_cue(p["clean_text"]),
            "rating_mismatch": rating_mismatch(r.local.label, ratings[i]) if ratings is not None else False,
        })
    return out
