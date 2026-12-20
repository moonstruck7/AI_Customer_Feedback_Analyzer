"""Build a fresh, unseen evaluation set (hold-out) for an honest final accuracy number.

    python scripts/make_holdout.py
Reads  data/feedback_all.csv and data/gold_labels.csv
Writes data/holdout_labels.csv   (id 101-200, empty label column)

Rules: 25 random rows per source, none of the texts already in gold_labels.csv.
Label them from the text only (same rules as before). Then run the cascade ONCE, without changing
the prompt, threshold or code in between:
    python scripts/score_gold.py data/holdout_labels.csv
    python scripts/score_gold_cascade.py data/holdout_labels.csv
"""
import pandas as pd

gold = pd.read_csv("data/gold_labels.csv")
pool = pd.read_csv("data/feedback_all.csv")
pool = pool[~pool["text"].isin(set(gold["text"]))].dropna(subset=["text"])
pool = pool[pool["text"].str.strip().str.len() > 0]

h = pool.groupby("source", group_keys=False).sample(25, random_state=7).reset_index(drop=True)
h.insert(0, "id", range(101, 101 + len(h)))
h["label"] = ""
h[["id", "text", "source", "label"]].to_csv("data/holdout_labels.csv", index=False)
print(f"wrote data/holdout_labels.csv: {len(h)} rows")
print(h["source"].value_counts().to_string())
