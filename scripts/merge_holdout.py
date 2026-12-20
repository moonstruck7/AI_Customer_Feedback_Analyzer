import pandas as pd

h = pd.read_csv("data/holdout_labels.csv").drop(columns=["label", "note"], errors="ignore")
d = pd.read_csv("holdout_labels_draft.csv")
out = h.merge(d, on="id")
assert len(out) == 100, len(out)
out.to_csv("data/holdout_labelled.csv", index=False, encoding="utf-8")
print("saved data/holdout_labelled.csv")
print(out["label"].value_counts())