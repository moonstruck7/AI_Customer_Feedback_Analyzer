"""Sensitivity check for the sentiment label thresholds (poster uses +/-0.25).

    python scripts/threshold_check.py
Reads data/gold_predictions.csv (written by score_gold.py: needs columns label, score).
Use the table in your report to show 0.25 is a reasonable choice. Do not tune on 100 rows.
"""
import pandas as pd

CLASSES = ["negative", "neutral", "positive"]
d = pd.read_csv("data/gold_predictions.csv")
d = d[d["label"].isin(CLASSES)]


def predict(s, t):
    return "positive" if s >= t else "negative" if s <= -t else "neutral"


def macro_f1(y, p):
    f = []
    for c in CLASSES:
        tp = ((p == c) & (y == c)).sum()
        fp = ((p == c) & (y != c)).sum()
        fn = ((p != c) & (y == c)).sum()
        f.append(2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0)
    return sum(f) / 3


rows = []
for t in [0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.60]:
    p = d["score"].map(lambda s: predict(s, t))
    rows.append({"threshold": t, "accuracy": round((p == d["label"]).mean(), 3),
                 "macro_f1": round(macro_f1(d["label"], p), 3),
                 "pred_neutral": int((p == "neutral").sum())})
print(f"{len(d)} rows; true neutral = {(d['label'] == 'neutral').sum()}")
print(pd.DataFrame(rows).to_string(index=False))
