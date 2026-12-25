"""Day 10: compare batch sizes, with and without length sorting. No Gemini calls.

Run: python scripts/tune_batch.py
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from nlp.sentiment import SentimentModel

pool = pd.read_csv("data/feedback_all.csv")["text"].dropna().astype(str).drop_duplicates()
texts = pool.sample(min(200, len(pool)), random_state=42).tolist()
by_length = sorted(texts, key=len)

model = SentimentModel()
model.predict_batch(texts[:8])  # warm-up

baseline = None
for name, data in (("original order", texts), ("sorted by length", by_length)):
    for size in (8, 16, 32):
        start = time.perf_counter()
        res = model.predict_batch(data, batch_size=size)
        secs = time.perf_counter() - start
        labels = {t: r.label for t, r in zip(data, res)}
        baseline = baseline or labels
        changed = sum(labels[t] != baseline[t] for t in texts)
        print(f"{name:17} batch {size:2}: {secs * 1000 / len(texts):6.1f} s per 1,000   labels changed: {changed}")
