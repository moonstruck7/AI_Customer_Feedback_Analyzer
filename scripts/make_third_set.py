"""Build the third (final) evaluation set: fresh rows never used for design or testing.

    python scripts/make_third_set.py [seed]          (default seed 11)
Reads  data/feedback_all.csv, data/gold_labels.csv, data/holdout_labelled.csv
Writes data/third_labels.csv      (ids 201-300, empty label column)

25 random rows per source, none of the texts already in the gold or hold-out sets.
Label from the text only using docs/labelling_rules.md. Then, once the code is frozen, run each of these once:
    python scripts/score_gold.py data/third_labels.csv
    python scripts/score_gold_cascade.py data/third_labels.csv
"""
import sys
from pathlib import Path

import pandas as pd

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 11

used = set()
for f in ["data/gold_labels.csv", "data/holdout_labelled.csv", "data/holdout_labels.csv"]:
    if Path(f).exists():
        used |= set(pd.read_csv(f)["text"].dropna())
print(f"{len(used)} texts excluded (already used)")

pool = pd.read_csv("data/feedback_all.csv").dropna(subset=["text"])
pool = pool[pool["text"].str.strip().str.len() > 0].drop_duplicates("text")
pool = pool[~pool["text"].isin(used)]

t = pool.groupby("source", group_keys=False).sample(25, random_state=seed).reset_index(drop=True)
assert not (set(t["text"]) & used), "overlap with an earlier set"
t.insert(0, "id", range(201, 201 + len(t)))
t["label"] = ""
t[["id", "text", "source", "label"]].to_csv("data/third_labels.csv", index=False, encoding="utf-8")
print(f"wrote data/third_labels.csv: {len(t)} rows")
print(t["source"].value_counts().to_string())
