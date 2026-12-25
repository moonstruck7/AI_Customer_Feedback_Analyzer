"""Pick 30 rows of the third set for BLIND labelling (you label them before looking at anyone else's labels).

    python scripts/make_blind_subset.py
Reads  data/third_labels.csv      Writes data/third_blind.csv   (id, text, source, label empty)
Label the 30 rows yourself from the text only (docs/labelling_rules.md), save, then run scripts/agreement.py.
"""
import pandas as pd

d = pd.read_csv("data/third_labels.csv")
b = d.groupby("source", group_keys=False).sample(8, random_state=5)   # 32 rows, 8 per source
b = b.sample(30, random_state=5).sort_values("id")
b = b[["id", "text", "source"]].assign(label="")
b.to_csv("data/third_blind.csv", index=False, encoding="utf-8")
print(f"wrote data/third_blind.csv: {len(b)} rows")
print(b["source"].value_counts().to_string())
