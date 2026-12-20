"""Measure what the LLM fallback adds: local-only vs full cascade on your gold labels.

Setup (PowerShell, same window):
    pip install google-genai
    $env:GEMINI_API_KEY = "your key from aistudio.google.com/apikey"
    $env:GEMINI_MODEL   = "a free-tier model name shown in Google AI Studio"
Run:
    python scripts/score_gold_cascade.py [labels_file]      (default data/gold_labels.csv)
Optional: $env:CONF_THRESHOLD = "0.60" to test the poster value; $env:LLM_MAX_REQUESTS_PER_DAY = "100".
Writes data/<name>_cascade.csv. Never commit your key.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from nlp.analyze import analyze_texts
from nlp.sentiment import CONF_THRESHOLD, Cascade, GeminiCompleter, LLMFallback, SentimentModel

CLASSES = ["negative", "neutral", "positive"]
GOLD = sys.argv[1] if len(sys.argv) > 1 else "data/gold_labels.csv"
OUT = f"data/{Path(GOLD).stem.replace('_labels', '')}_cascade.csv"
df = pd.read_csv(GOLD)
df = df[df["label"].isin(CLASSES)].reset_index(drop=True)

fb = LLMFallback(GeminiCompleter(), max_requests_per_day=int(os.getenv("LLM_MAX_REQUESTS_PER_DAY", "100")))
cascade = Cascade(SentimentModel(), fb)
rows = analyze_texts(df["text"].tolist(), cascade=cascade)

r = pd.DataFrame(rows)
df["local_pred"], df["final_pred"] = r["local_label"], r["label"]
df["source_used"], df["reason"], df["status"] = r["source"], r["fallback_reason"], r["fallback_status"]
df["language"] = r["language"]
df.to_csv(OUT, index=False)

local_ok, final_ok = df["local_pred"] == df["label"], df["final_pred"] == df["label"]
routed = df["reason"].notna()
print(f"\nThreshold {CONF_THRESHOLD}; {len(df)} rows; routed to LLM: {int(routed.sum())} "
      f"(status done: {int((df['status'] == 'done').sum())}, unavailable: {int((df['status'] == 'unavailable').sum())})")
print(f"Local-only accuracy: {local_ok.mean():.1%}")
print(f"Cascade accuracy:    {final_ok.mean():.1%}")
print(f"Errors fixed by LLM: {int((~local_ok & final_ok).sum())}   "
      f"correct answers broken by LLM: {int((local_ok & ~final_ok).sum())}")
print(f"On routed rows only: local {local_ok[routed].mean():.1%} -> cascade {final_ok[routed].mean():.1%}")
print("\nCascade accuracy by source:")
print(final_ok.groupby(df["source"]).mean().round(2))
print(f"\nLLM requests used today: {fb.requests_used_today()}   stats: {fb.stats}")
print("\nStill wrong after cascade:")
print(df[~final_ok][["id", "source", "label", "local_pred", "final_pred", "source_used", "reason"]].to_string(index=False))
