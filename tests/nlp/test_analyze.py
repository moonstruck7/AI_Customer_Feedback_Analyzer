from nlp.analyze import analyze_texts
from nlp.sentiment import SentimentModel


class FakePipe:
    def __call__(self, texts, batch_size=32):
        out = []
        for t in texts:
            if "great" in t.lower():
                out.append([{"label": "positive", "score": 0.95}, {"label": "neutral", "score": 0.04}, {"label": "negative", "score": 0.01}])
            elif "achcha" in t:
                out.append([{"label": "neutral", "score": 0.8}, {"label": "positive", "score": 0.1}, {"label": "negative", "score": 0.1}])
            else:
                out.append([{"label": "neutral", "score": 0.45}, {"label": "positive", "score": 0.30}, {"label": "negative", "score": 0.25}])
        return out


def test_analyze_flags_and_order():
    rows = analyze_texts(["Great app, mail a@b.com", "bahut achcha hua", "meh it was fine I guess ok", "", "😲😲"],
                         model=SentimentModel(pipe=FakePipe()))
    assert [r["fallback_reason"] for r in rows] == [None, "non_english", "low_confidence", "empty", "unknown_language"]
    assert rows[0]["label"] == "positive" and rows[0]["pii"] == {"EMAIL": 1}
    assert "[EMAIL]" in rows[0]["clean_text"] and rows[0]["needs_fallback"] is False
    assert rows[3]["text_hash"] is None and rows[3]["needs_fallback"] is True
