"""Day 4 - transformer sentiment model + signed score.

    model = SentimentModel()                 # loads lazily on first use
    r = model.predict("Great app, very fast")
    r.label        "positive" | "neutral" | "negative"
    r.score        S = P(pos) - P(neg), in [-1, +1]
    r.confidence   highest class probability (used by the LLM-fallback cascade, < 0.60)
    r.probs        {"negative": .., "neutral": .., "positive": ..}

Label rule (from the project poster): S >= 0.25 -> positive, S <= -0.25 -> negative,
otherwise neutral. Note the label comes from S, not from the argmax class.

Model: cardiffnlp/twitter-roberta-base-sentiment-latest (3 classes, English).
Install: pip install torch transformers
"""
from dataclasses import dataclass

MODEL_NAME = "cardiffnlp/twitter-roberta-base-sentiment-latest"
POS_THRESHOLD = 0.25
NEG_THRESHOLD = -0.25
CLASSES = ("negative", "neutral", "positive")

_LABEL_ALIASES = {
    "label_0": "negative", "label_1": "neutral", "label_2": "positive",
    "neg": "negative", "neu": "neutral", "pos": "positive",
}


@dataclass(frozen=True)
class SentimentResult:
    label: str
    score: float
    confidence: float
    probs: dict


def _norm_label(name: str) -> str:
    n = str(name).strip().lower()
    return _LABEL_ALIASES.get(n, n)


def score_from_probs(probs: dict) -> SentimentResult:
    """Turn class probabilities into a SentimentResult (pure function, no model needed)."""
    p = {c: float(probs.get(c, 0.0)) for c in CLASSES}
    total = sum(p.values())
    if total <= 0:
        return SentimentResult("neutral", 0.0, 0.0, {c: 0.0 for c in CLASSES})
    p = {c: v / total for c, v in p.items()}
    s = p["positive"] - p["negative"]
    if s >= POS_THRESHOLD:
        label = "positive"
    elif s <= NEG_THRESHOLD:
        label = "negative"
    else:
        label = "neutral"
    return SentimentResult(label, round(s, 4), round(max(p.values()), 4), {c: round(v, 4) for c, v in p.items()})


class SentimentModel:
    def __init__(self, model_name: str = MODEL_NAME, pipe=None, max_length: int = 512):
        self.model_name = model_name
        self.max_length = max_length
        self._pipe = pipe  # inject a fake pipeline in tests

    def _load(self):
        if self._pipe is None:
            import torch
            from transformers import pipeline
            device = 0 if torch.cuda.is_available() else -1
            self._pipe = pipeline("text-classification", model=self.model_name, top_k=None,
                                  truncation=True, max_length=self.max_length, device=device)
        return self._pipe

    def predict(self, text) -> SentimentResult:
        return self.predict_batch([text])[0]

    def predict_batch(self, texts, batch_size: int = 32):
        """Results in the same order as texts. Empty/non-string texts give a neutral, 0-confidence result."""
        texts = list(texts)
        results = [score_from_probs({})] * len(texts)
        idx = sorted((i for i, t in enumerate(texts) if isinstance(t, str) and t.strip()),key=lambda i: len(texts[i]))
        if not idx:
            return results
        pipe = self._load()
        outputs = pipe([texts[i] for i in idx], batch_size=batch_size)
        for i, out in zip(idx, outputs):
            results[i] = score_from_probs({_norm_label(d["label"]): d["score"] for d in out})
        return results
