"""Merge a draft label file (id, label, note) into a freshly generated third set, by id.

    python scripts/merge_labels.py [labels_file] [draft_file]
Defaults: data/third_labels.csv and third_labels_draft.csv.  Writes data/third_labelled.csv.
Merging by id (instead of copy-paste) keeps text and labels aligned, and the text stays UTF-8.
Afterwards review every label and correct the ones you disagree with (Google Sheets or VS Code, not Excel).
"""
import sys
from pathlib import Path

import pandas as pd

src = sys.argv[1] if len(sys.argv) > 1 else "data/third_labels.csv"
draft = sys.argv[2] if len(sys.argv) > 2 else "third_labels_draft.csv"
out = str(Path(src).with_name(Path(src).stem.replace("_labels", "") + "_labelled.csv"))

h = pd.read_csv(src).drop(columns=["label", "note"], errors="ignore")
d = pd.read_csv(draft)
m = h.merge(d, on="id")
assert len(m) == len(h), f"{len(h)} rows in {src} but only {len(m)} matched the draft"
m.to_csv(out, index=False, encoding="utf-8")
print(f"saved {out}")
print(m["label"].value_counts().to_string())
