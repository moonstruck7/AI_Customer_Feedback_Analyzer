"""Day 15 benchmark: time per 1,000 items, LLM fallback %, LLM requests.

Run (same window as your GEMINI_API_KEY / GEMINI_MODEL):
    python scripts/benchmark.py
"""
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from nlp.analyze import analyze_texts
from nlp.sentiment import CONF_THRESHOLD, Cascade, GeminiCompleter, LLMFallback, SentimentModel

pool = pd.read_csv("data/feedback_all.csv")["text"].dropna().astype(str).drop_duplicates()
big = pool.sample(1000, replace=len(pool) < 1000, random_state=42).tolist()
small = pool.sample(min(100, len(pool)), random_state=7).tolist()

model = SentimentModel()
model.predict_batch(big[:8])  # warm-up, so model loading is not timed

start = time.perf_counter()
model.predict_batch(big)
local_s = time.perf_counter() - start

fb = LLMFallback(GeminiCompleter(), max_requests_per_day=int(os.getenv("LLM_MAX_REQUESTS_PER_DAY", "100")))
start = time.perf_counter()
rows = pd.DataFrame(analyze_texts(small, cascade=Cascade(model, fb, edge_routing=False)))
full_s = time.perf_counter() - start

routed = int(rows["fallback_reason"].notna().sum())
failed = int((rows["fallback_status"] == "unavailable").sum())
report = "\n".join([
    f"Model: {os.getenv('GEMINI_MODEL')}   threshold: {CONF_THRESHOLD}",
    f"Local model only: {local_s:.1f} s per 1,000 items",
    f"Full cascade: {full_s:.1f} s for {len(small)} items (about {full_s * 1000 / len(small):.0f} s per 1,000)",
    f"LLM fallback: {routed}/{len(small)} = {routed / len(small):.0%}   unavailable: {failed}",
    f"LLM stats: {fb.stats}",
])
print(report)
Path("results").mkdir(exist_ok=True)
Path("results/benchmark.txt").write_text(report + "\n", encoding="utf-8")
