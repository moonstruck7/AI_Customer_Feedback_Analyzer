"""Day 6 - NLP cascade: local transformer first, LLM fallback only when needed.

    cascade = Cascade(SentimentModel(), fallback=None)         # Day 7 plugs the LLM in here
    results = cascade.run(clean_texts, languages)

Routing rule (first match wins), see routing_reason():
    empty text                  -> "empty"            (never sent to the LLM)
    language == "und"           -> "unknown_language"
    language != "en"            -> "non_english"      (English-only model is confidently wrong here)
    confidence < CONF_THRESHOLD -> "low_confidence"   (default 0.70)
    Day 8, only with Cascade(edge_routing=True):
    rating contradicts label    -> "rating_mismatch"
    sarcasm pattern in text     -> "sarcasm_cue"
    otherwise                   -> None (keep the local result)

Fallback interface (what Day 7's LLM class must implement):
    fallback(texts: list[str]) -> list[SentimentResult | None]
    same length and order as texts; return None for an item it could not score
    (API error, cost cap reached). That item keeps its local result and gets
    fallback_status = "unavailable".
"""
import os
from collections import Counter
from dataclasses import dataclass
from typing import Optional

from .edge_cases import rating_mismatch, sarcasm_cue
from .model import SentimentResult

# 0.70 chosen from the gold-set routing table (0.6-0.7 confidence was only ~50% accurate).
# Override without editing code: set env var CONF_THRESHOLD (e.g. 0.60).
CONF_THRESHOLD = float(os.getenv("CONF_THRESHOLD", "0.70"))


def routing_reason(clean_text, language, confidence, conf_threshold=CONF_THRESHOLD,
                   rating_mismatch=False, sarcasm=False) -> Optional[str]:
    if not clean_text:
        return "empty"
    if language == "und":
        return "unknown_language"
    if language != "en":
        return "non_english"
    if confidence < conf_threshold:
        return "low_confidence"
    if rating_mismatch:          # only set when Cascade(edge_routing=True) and a rating was supplied
        return "rating_mismatch"
    if sarcasm:                  # only set when Cascade(edge_routing=True)
        return "sarcasm_cue"
    return None


@dataclass(frozen=True)
class CascadeResult:
    label: str
    score: float
    confidence: float
    source: str                      # "local" | "llm"  (who produced label/score/confidence)
    fallback_reason: Optional[str]   # why the item was routed, None if it was not
    fallback_status: str             # "not_needed" | "done" | "unavailable" | "skipped" (empty text)
    local: SentimentResult           # the local model's own result, kept for audit/evaluation


class Cascade:
    def __init__(self, model, fallback=None, conf_threshold: float = CONF_THRESHOLD, edge_routing: bool = False):
        self.model = model
        self.fallback = fallback
        self.conf_threshold = conf_threshold
        self.edge_routing = edge_routing   # Day 8, off by default: also route sarcasm cues and rating mismatches
        self.stats = Counter()

    def run(self, texts, languages=None, ratings=None, batch_size: int = 32):
        texts = list(texts)
        languages = list(languages) if languages is not None else ["en"] * len(texts)
        if len(languages) != len(texts):
            raise ValueError("languages must have the same length as texts")

        local = self.model.predict_batch(texts, batch_size=batch_size)
        if ratings is not None and len(ratings) != len(texts):
            raise ValueError("ratings must have the same length as texts")
        reasons = []
        for i, (t, lang, r) in enumerate(zip(texts, languages, local)):
            mismatch = sarcasm = False
            if self.edge_routing:
                sarcasm = sarcasm_cue(t)
                mismatch = ratings is not None and rating_mismatch(r.label, ratings[i])
            reasons.append(routing_reason(t, lang, r.confidence, self.conf_threshold, mismatch, sarcasm))

        call_idx = [i for i, rs in enumerate(reasons) if rs and rs != "empty"]
        llm = {}
        if self.fallback is not None and call_idx:
            outs = self.fallback([texts[i] for i in call_idx])
            if len(outs) != len(call_idx):
                raise ValueError("fallback must return one result (or None) per input text")
            llm = {i: o for i, o in zip(call_idx, outs) if o is not None}

        results = []
        for i, (r, rs) in enumerate(zip(local, reasons)):
            if rs is None:
                status = "not_needed"
            elif rs == "empty":
                status = "skipped"
            elif i in llm:
                status = "done"
            else:
                status = "unavailable"
            used = llm.get(i, r)
            results.append(CascadeResult(used.label, used.score, used.confidence,
                                         "llm" if i in llm else "local", rs, status, r))
            self.stats["total"] += 1
            if rs:
                self.stats["routed"] += 1
                self.stats[f"reason:{rs}"] += 1
            if i in llm:
                self.stats["llm_used"] += 1
        return results

    def summary(self) -> dict:
        total = self.stats["total"]
        out = dict(self.stats)
        out["routed_pct"] = round(100 * self.stats["routed"] / total, 1) if total else 0.0
        return out
