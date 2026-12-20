"""Run the sentiment model on your 100 hand-labelled rows and report accuracy.

    python scripts/score_gold.py [labels_file]      (default data/gold_labels.csv)
Reads  the labels file   (columns: id, text, source, label)
Writes data/<name>_predictions.csv   (gold_labels.csv -> gold_predictions.csv)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from nlp.preprocess import preprocess
from nlp.sentiment import SentimentModel

CLASSES = ["negative", "neutral", "positive"]

GOLD = sys.argv[1] if len(sys.argv) > 1 else "data/gold_labels.csv"
OUT = f"data/{Path(GOLD).stem.replace('_labels', '')}_predictions.csv"
df = pd.read_csv(GOLD)
df = df[df["label"].isin(CLASSES)].reset_index(drop=True)
print(f"{len(df)} labelled rows")

df["clean_text"] = [preprocess(t)["clean_text"] for t in df["text"]]
res = SentimentModel().predict_batch(df["clean_text"].tolist())
df["pred"] = [r.label for r in res]
df["score"] = [r.score for r in res]
df["confidence"] = [r.confidence for r in res]
df.to_csv(OUT, index=False)

acc = (df["pred"] == df["label"]).mean()
f1s = []
for c in CLASSES:
    tp = ((df["pred"] == c) & (df["label"] == c)).sum()
    fp = ((df["pred"] == c) & (df["label"] != c)).sum()
    fn = ((df["pred"] != c) & (df["label"] == c)).sum()
    f1s.append(2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0)
print(f"\nAccuracy: {acc:.1%}   Macro-F1: {sum(f1s) / 3:.3f}")
print("\nConfusion matrix (rows = your label, columns = model):")
print(pd.crosstab(df["label"], df["pred"]).reindex(index=CLASSES, columns=CLASSES, fill_value=0))
print("\nAccuracy by source:")
print(df.assign(ok=df["pred"] == df["label"]).groupby("source")["ok"].mean().round(2))
print(f"\nLow-confidence rows (< 0.60): {(df['confidence'] < 0.60).sum()}")
print("\nWrong predictions:")
print(df[df["pred"] != df["label"]][["id", "source", "label", "pred", "score", "confidence"]].to_string(index=False))
