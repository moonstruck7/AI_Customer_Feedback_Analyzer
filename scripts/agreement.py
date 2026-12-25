"""Agreement between your blind labels and a second labelling (for example the AI draft).

    python scripts/agreement.py [your_blind_file] [other_labels_file]
Defaults: data/third_blind.csv and third_labels_draft.csv. Both need columns id and label.
Prints agreement, Cohen's kappa, a confusion table and every disagreement.
"""
import sys

import pandas as pd

CLASSES = ["negative", "neutral", "positive"]
a = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "data/third_blind.csv")
b = pd.read_csv(sys.argv[2] if len(sys.argv) > 2 else "third_labels_draft.csv")
m = a[["id", "label"]].merge(b[["id", "label"]], on="id", suffixes=("_you", "_other"))
m = m[m["label_you"].isin(CLASSES) & m["label_other"].isin(CLASSES)]
n = len(m)
if n == 0:
    sys.exit("No rows with valid labels in both files. Did you fill the label column?")
po = (m["label_you"] == m["label_other"]).mean()
pe = sum((m["label_you"] == c).mean() * (m["label_other"] == c).mean() for c in CLASSES)
kappa = (po - pe) / (1 - pe) if pe < 1 else float("nan")
print(f"{n} rows compared; agreement {po:.1%}; Cohen's kappa {kappa:.2f}")
print(pd.crosstab(m["label_you"], m["label_other"]).reindex(index=CLASSES, columns=CLASSES, fill_value=0))
d = m[m["label_you"] != m["label_other"]]
print(f"\nDisagreements ({len(d)}):")
print(d.to_string(index=False))
