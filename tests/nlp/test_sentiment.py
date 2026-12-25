import pytest

from nlp.sentiment import SentimentModel, score_from_probs


def test_score_is_pos_minus_neg():
    r = score_from_probs({"negative": 0.1, "neutral": 0.2, "positive": 0.7})
    assert r.score == 0.6 and r.label == "positive" and r.confidence == 0.7


def test_threshold_boundaries():
    assert score_from_probs({"negative": 0.0, "neutral": 0.75, "positive": 0.25}).label == "positive"   # S = 0.25
    assert score_from_probs({"negative": 0.25, "neutral": 0.75, "positive": 0.0}).label == "negative"   # S = -0.25
    assert score_from_probs({"negative": 0.1, "neutral": 0.66, "positive": 0.24}).label == "neutral"    # S = 0.14


def test_probs_are_renormalised():
    r = score_from_probs({"negative": 1, "neutral": 1, "positive": 2})
    assert r.probs["positive"] == 0.5 and r.score == 0.25


def test_empty_probs():
    r = score_from_probs({})
    assert (r.label, r.score, r.confidence) == ("neutral", 0.0, 0.0)


class FakePipe:
    """Mimics transformers pipeline(top_k=None): list in -> list of list of {label, score}."""
    def __init__(self):
        self.seen = []

    def __call__(self, texts, batch_size=32):
        self.seen += texts
        out = []
        for t in texts:
            if "love" in t:
                out.append([{"label": "positive", "score": 0.9}, {"label": "neutral", "score": 0.07}, {"label": "negative", "score": 0.03}])
            elif "hate" in t:
                out.append([{"label": "LABEL_0", "score": 0.8}, {"label": "LABEL_1", "score": 0.15}, {"label": "LABEL_2", "score": 0.05}])
            else:
                out.append([{"label": "neutral", "score": 0.8}, {"label": "positive", "score": 0.1}, {"label": "negative", "score": 0.1}])
        return out


def test_batch_order_and_empties():
    pipe = FakePipe()
    m = SentimentModel(pipe=pipe)
    res = m.predict_batch(["I love it", "", None, "I hate it", "ok"])
    assert [r.label for r in res] == ["positive", "neutral", "neutral", "negative", "neutral"]
    assert res[1].confidence == 0.0 and res[2].confidence == 0.0
    assert pipe.seen == ["ok", "I love it", "I hate it"]   # shortest first; empties never reach the model

def test_all_empty_does_not_load_model():
    m = SentimentModel()   # no pipe: would try to import transformers if it were loaded
    assert [r.label for r in m.predict_batch(["", "  ", None])] == ["neutral"] * 3


def test_predict_single():
    assert SentimentModel(pipe=FakePipe()).predict("I love it").label == "positive"
