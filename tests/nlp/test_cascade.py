import pytest

from nlp.analyze import analyze_texts
from nlp.sentiment import Cascade, SentimentResult, routing_reason, score_from_probs


class FakeModel:
    """confidence is driven by the text: 'sure' -> high, anything else -> low."""
    def predict_batch(self, texts, batch_size=32):
        out = []
        for t in texts:
            if not t:
                out.append(score_from_probs({}))
            elif "sure" in t:
                out.append(score_from_probs({"negative": 0.02, "neutral": 0.08, "positive": 0.90}))
            else:
                out.append(score_from_probs({"negative": 0.30, "neutral": 0.40, "positive": 0.30}))
        return out


class FakeLLM:
    def __init__(self, fail_on=()):
        self.calls, self.fail_on = [], fail_on

    def __call__(self, texts):
        self.calls.append(list(texts))
        return [None if any(f in t for f in self.fail_on)
                else SentimentResult("negative", -0.8, 0.9, {"negative": 0.9, "neutral": 0.1, "positive": 0.0})
                for t in texts]


def test_routing_reason_precedence():
    assert routing_reason("", "en", 0.0) == "empty"
    assert routing_reason("x", "und", 0.9) == "unknown_language"
    assert routing_reason("x", "hi", 0.99) == "non_english"
    assert routing_reason("x", "en", 0.69) == "low_confidence"
    assert routing_reason("x", "en", 0.70) is None
    assert routing_reason("x", "en", 0.65, conf_threshold=0.60) is None


def test_no_fallback_keeps_local_and_marks_unavailable():
    c = Cascade(FakeModel())
    r = c.run(["sure thing", "unclear text"], ["en", "en"])
    assert [x.fallback_status for x in r] == ["not_needed", "unavailable"]
    assert all(x.source == "local" for x in r)


def test_fallback_called_only_for_routed_nonempty_and_order_kept():
    llm = FakeLLM()
    c = Cascade(FakeModel(), fallback=llm)
    texts = ["sure a", "", "unclear b", "sure c", "sure d"]
    langs = ["en", "en", "en", "hi", "en"]
    r = c.run(texts, langs)
    assert llm.calls == [["unclear b", "sure c"]]          # empty and confident-English never sent
    assert [x.source for x in r] == ["local", "local", "llm", "llm", "local"]
    assert [x.fallback_status for x in r] == ["not_needed", "skipped", "done", "done", "not_needed"]
    assert [x.fallback_reason for x in r] == [None, "empty", "low_confidence", "non_english", None]
    assert r[2].label == "negative" and r[2].local.label == "neutral"   # local result kept for audit


def test_fallback_failure_keeps_local():
    c = Cascade(FakeModel(), fallback=FakeLLM(fail_on=("bad",)))
    r = c.run(["unclear ok", "unclear bad"], ["en", "en"])
    assert [x.fallback_status for x in r] == ["done", "unavailable"]
    assert r[1].source == "local" and r[1].label == "neutral"


def test_fallback_not_called_when_nothing_routed():
    llm = FakeLLM()
    Cascade(FakeModel(), fallback=llm).run(["sure 1", "sure 2"], ["en", "en"])
    assert llm.calls == []


def test_wrong_length_fallback_raises():
    with pytest.raises(ValueError):
        Cascade(FakeModel(), fallback=lambda texts: []).run(["unclear"], ["en"])


def test_stats_summary():
    c = Cascade(FakeModel(), fallback=FakeLLM())
    c.run(["sure 1", "unclear", "sure 3", ""], ["en", "en", "hi", "en"])
    s = c.summary()
    assert s["total"] == 4 and s["routed"] == 3 and s["llm_used"] == 2
    assert s["reason:non_english"] == 1 and s["reason:low_confidence"] == 1 and s["reason:empty"] == 1
    assert s["routed_pct"] == 75.0


def test_analyze_texts_with_fallback():
    rows = analyze_texts(["I am sure it is fine", "hmm unclear bahut achcha hua"],
                         model=FakeModel(), fallback=FakeLLM())
    assert rows[0]["source"] == "local" and rows[0]["needs_fallback"] is False
    assert rows[1]["source"] == "llm" and rows[1]["label"] == "negative" and rows[1]["local_label"] == "neutral"
