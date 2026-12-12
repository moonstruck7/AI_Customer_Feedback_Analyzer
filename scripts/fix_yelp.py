import pandas as pd
fix = {78: "negative", 79: "positive", 80: "positive", 81: "negative", 89: "positive",
       90: "positive", 94: "positive", 95: "negative", 96: "negative", 97: "negative", 100: "positive"}
g = pd.read_csv("data/gold_labels.csv")
g.loc[g["id"].isin(fix), "label"] = g["id"].map(fix)
g.to_csv("data/gold_labels.csv", index=False)
print(g[g["id"].isin(fix)][["id", "label"]].to_string(index=False))