"""Check how well model confidence predicts errors, and what each routing threshold costs.

    python scripts/confidence_check.py
Reads data/gold_predictions.csv (from score_gold.py: needs text/clean_text, label, pred, confidence).
Use the two tables in your report to justify the 0.60 threshold and the non-English rule.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from nlp.preprocess import detect_language

d = pd.read_csv("data/gold_predictions.csv")
col = "clean_text" if "clean_text" in d.columns else "text"
d["language"] = d[col].map(lambda t: detect_language(t)[0])
d["wrong"] = d["pred"] != d["label"]
n, errs = len(d), int(d["wrong"].sum())
print(f"{n} rows, {errs} wrong ({errs / n:.0%}); non-English rows: {(d['language'] != 'en').sum()}")

bins = [0, 0.5, 0.6, 0.7, 0.8, 0.9, 1.01]
d["bucket"] = pd.cut(d["confidence"], bins=bins, right=False)
t1 = d.groupby("bucket", observed=True)["wrong"].agg(rows="size", wrong="sum")
t1["accuracy"] = (1 - t1["wrong"] / t1["rows"]).round(2)
print("\nAccuracy by confidence bucket:")
print(t1.to_string())

rows = []
for t in [0.5, 0.6, 0.7, 0.8, 0.9]:
    for lang_rule in (False, True):
        routed = (d["confidence"] < t) | ((d["language"] != "en") if lang_rule else False)
        caught = int((routed & d["wrong"]).sum())
        kept = d[~routed]
        rows.append({"threshold": t, "non_english_rule": lang_rule, "routed_rows": int(routed.sum()),
                     "routed_%": round(100 * routed.mean(), 1), "errors_caught": caught,
                     "errors_caught_%": round(100 * caught / errs, 1) if errs else 0.0,
                     "accuracy_of_kept": round(1 - kept["wrong"].mean(), 3) if len(kept) else None})
print("\nRouting cost vs benefit:")
print(pd.DataFrame(rows).to_string(index=False))
