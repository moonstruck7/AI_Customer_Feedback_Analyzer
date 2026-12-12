import pandas as pd
pd.set_option("display.max_colwidth", 90, "display.width", 200)
d = pd.read_csv("data/gold_predictions.csv")
print(d[d.source == "yelp"][["id", "label", "pred", "text"]].to_string(index=False))