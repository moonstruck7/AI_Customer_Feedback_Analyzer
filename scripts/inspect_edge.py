"""Look at what the Day 8 rules actually flag. Save as scripts/inspect_edge.py and run:
    python scripts/inspect_edge.py
Part 1: rows in the development set that are not detected as English (check the codes by eye).
Part 2: how many of all collected rows the sarcasm rule flags, with examples (judge precision by eye).
Part 3: rows where the star rating contradicts the model's label (needs data/gold_predictions.csv).
Text is cut to 110 characters so the output stays readable.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from nlp.preprocess import clean_text, detect_language
from nlp.sentiment import rating_mismatch, sarcasm_cue

pd.set_option("display.width", 200, "display.max_colwidth", 110)


def short(t):
    return " ".join(str(t).split())[:110]


d = pd.read_csv("data/gold_predictions.csv")
col = "clean_text" if "clean_text" in d.columns else "text"
d["language"] = d[col].map(lambda t: detect_language(t)[0])
print("PART 1 - development rows not detected as English:")
x = d[d["language"] != "en"][["id", "source", "language", "label", "pred", col]].copy()
x[col] = x[col].map(short)
print(x.to_string(index=False))

all_rows = pd.read_csv("data/feedback_all.csv")
all_rows["c"] = all_rows["text"].map(clean_text)
flag = all_rows[all_rows["c"].map(sarcasm_cue)]
print(f"\nPART 2 - sarcasm rule flags {len(flag)} of {len(all_rows)} collected rows. First 25:")
x = flag[["source", "rating", "c"]].head(25).copy()
x["c"] = x["c"].map(short)
print(x.to_string(index=False))

pool = all_rows[["text", "rating"]].drop_duplicates("text")
m = d.merge(pool, on="text", how="left")
m["mismatch"] = [rating_mismatch(p, r) for p, r in zip(m["pred"], m["rating"])]
print("\nPART 3 - development rows where rating contradicts the model label:")
x = m[m["mismatch"]][["id", "source", "rating", "label", "pred", "confidence", col]].copy()
x[col] = x[col].map(short)
print(x.to_string(index=False))
