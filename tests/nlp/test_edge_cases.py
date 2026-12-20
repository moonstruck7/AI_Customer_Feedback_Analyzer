import math

import pytest

from nlp.analyze import analyze_texts
from nlp.sentiment import Cascade, is_request, rating_mismatch, routing_reason, sarcasm_cue, score_from_probs


def test_sarcasm_cues():
    for t in ["Oh great, another crash", "yeah right, works perfectly", "Thanks for nothing",
              'The "wonderful" staff ignored us', "just great, it broke again", "wow so helpful /s", "sure 🙄"]:
        assert sarcasm_cue(t), t
    for t in ["Great app, very fast", "I love this phone", "works as described", "I loved how it twisted and turned",
              "treated us as if we were royalty", "So much for a quiet dinner, but the food was fine", "", None]:
        assert not sarcasm_cue(t), t


def test_rating_mismatch():
    assert rating_mismatch("positive", 1) and rating_mismatch("positive", 2)
    assert rating_mismatch("negative", 5) and rating_mismatch("negative", 4)
    assert not rating_mismatch("positive", 5) and not rating_mismatch("negative", 1)
    assert not rating_mismatch("neutral", 1) and not rating_mismatch("neutral", 5)
    for bad in (None, float("nan"), "n/a"):
        assert not rating_mismatch("positive", bad)


def test_is_request():
    for t in ["cancel purchase", "how do I change my address", "can you help me to edit order", "I want assistance editing purchase",
              "i cannot swap a product of order"]:
        assert is_request(t), t
    for t in ["This is a scam, cancel my order now", "Great app", "worst service ever, I want a refund", "", None,
              "I need to say the food was wonderful and the staff were great and everything about the evening was lovely and "
              "I would come back again and again and tell all my friends about it every single time"]:
        assert not is_request(t), t


def test_routing_reason_edge_priority():
    assert routing_reason("x", "en", 0.9, rating_mismatch=True) == "rating_mismatch"
    assert routing_reason("x", "en", 0.9, sarcasm=True) == "sarcasm_cue"
    assert routing_reason("x", "en", 0.9, rating_mismatch=True, sarcasm=True) == "rating_mismatch"
    assert routing_reason("x", "en", 0.5, rating_mismatch=True) == "low_confidence"   # higher priority
    assert routing_reason("x", "hi", 0.9, sarcasm=True) == "non_english"


class FakePositive:
    def predict_batch(self, texts, batch_size=32):
        return [score_from_probs({"negative": 0.02, "neutral": 0.08, "positive": 0.90}) if t else score_from_probs({})
                for t in texts]


def test_edge_routing_off_by_default():
    r = Cascade(FakePositive()).run(["it works", "oh great, another crash"], ["en", "en"], ratings=[1, 5])
    assert [x.fallback_reason for x in r] == [None, None]


def test_edge_routing_on():
    c = Cascade(FakePositive(), edge_routing=True)
    r = c.run(["it works", "oh great, another crash", "all good"], ["en", "en", "en"], ratings=[1, 5, None])
    assert [x.fallback_reason for x in r] == ["rating_mismatch", "sarcasm_cue", None]
    assert c.summary()["reason:rating_mismatch"] == 1


def test_edge_routing_without_ratings_only_uses_sarcasm():
    r = Cascade(FakePositive(), edge_routing=True).run(["it works", "yeah right"], ["en", "en"])
    assert [x.fallback_reason for x in r] == [None, "sarcasm_cue"]


def test_ratings_length_checked():
    with pytest.raises(ValueError):
        Cascade(FakePositive(), edge_routing=True).run(["a"], ["en"], ratings=[1, 2])


def test_analyze_texts_reports_signals():
    rows = analyze_texts(["cancel purchase {{Order Number}}", "Oh great, another crash", "works fine"],
                         model=FakePositive(), ratings=[None, 5, 1], edge_routing=True)
    assert [r["is_request"] for r in rows] == [True, False, False]
    assert [r["sarcasm_cue"] for r in rows] == [False, True, False]
    assert [r["rating_mismatch"] for r in rows] == [False, False, True]
    assert [r["fallback_reason"] for r in rows] == [None, "sarcasm_cue", "rating_mismatch"]
