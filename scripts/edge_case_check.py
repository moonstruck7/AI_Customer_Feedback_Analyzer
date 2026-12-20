"""Development check for the Day 8 edge-case rules. Uses the DEVELOPMENT set only.

    python scripts/edge_case_check.py
Reads  data/gold_predictions.csv  (from: python scripts/score_gold.py)
       data/feedback_all.csv      (only to look up star ratings by text)
Prints: language codes per source, how much extra routing each rule would add (cost)
and how many wrong answers it would catch (benefit), plus ticket requests that the model scores negative.

Do NOT use data/holdout_*.csv for this: the hold-out set already informed the Day 8 changes (the Marathi miss).
Any accuracy claim about these rules needs a fresh third labelled set.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd

from nlp.preprocess import detect_language
from nlp.sentiment import CONF_THRESHOLD, is_request, rating_mismatch, sarcasm_cue

d = pd.read_csv("data/gold_predictions.csv")
pool = pd.read_csv("data/feedback_all.csv")[["text", "rating"]].drop_duplicates("text")
d = d.merge(pool, on="text", how="left")
col = "clean_text" if "clean_text" in d.columns else "text"

d["language"] = d[col].map(lambda t: detect_language(t)[0])
d["wrong"] = d["pred"] != d["label"]
d["base_routed"] = (d["confidence"] < CONF_THRESHOLD) | (d["language"] != "en")
d["sarcasm"] = d[col].map(sarcasm_cue)
d["mismatch"] = [rating_mismatch(p, r) for p, r in zip(d["pred"], d["rating"])]
d["request"] = d[col].map(is_request)

n, errs = len(d), int(d["wrong"].sum())
print(f"{n} rows, {errs} wrong; baseline cascade routes {int(d['base_routed'].sum())} rows "
      f"and covers {int((d['base_routed'] & d['wrong']).sum())} of the errors\n")

print("Language codes by source:")
print(pd.crosstab(d["source"], d["language"]).to_string())

print("\nExtra routing from each Day 8 rule (rows NOT already routed by the baseline):")
rows = []
for name, flag in [("sarcasm_cue", d["sarcasm"]), ("rating_mismatch", d["mismatch"])]:
    new = flag & ~d["base_routed"]
    rows.append({"rule": name, "flagged_total": int(flag.sum()), "newly_routed": int(new.sum()),
                 "of_which_wrong (benefit)": int((new & d["wrong"]).sum()),
                 "of_which_right (wasted calls)": int((new & ~d["wrong"]).sum())})
print(pd.DataFrame(rows).to_string(index=False))

t = d[d["source"] == "ticket"]
print(f"\nTickets: {len(t)} rows, {int(t['request'].sum())} look like plain requests")
tr = t[t["request"]]
print(f"  requests the model scored negative: {int((tr['pred'] == 'negative').sum())}")
print(f"  requests we labelled neutral / negative: {int((tr['label'] == 'neutral').sum())} / {int((tr['label'] == 'negative').sum())}")
print("  -> if you adopt 'emotionless requests are neutral', the negative-labelled requests need relabelling.")
